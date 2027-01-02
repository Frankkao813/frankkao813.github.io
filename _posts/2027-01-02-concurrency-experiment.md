---
title: "Concurrency Experiment: Thread pool vs. Redis"
date: 2027-01-02 00:00:00 +0800
categories: [Engineering, Backend]
tags: [redis, celery, concurrency, threadpool]
pin: true
math: true
mermaid: true
---


### Background

While developing an automated essay grading application, I encountered a performance bottleneck caused by sequential LLM API calls. As the number of essays increases, the total processing time grows substantially, making sequential execution increasingly impractical.

To address this issue, I considered two approaches:

- Native concurrency: executing multiple tasks concurrently using Python's built-in concurrency mechanisms.
- Distributed task processing: using Redis as a message broker and Celery as a task execution framework.

Before integrating either approach into the essay grading application, I decided to build a smaller, independent project to explore the underlying technologies, understand their architectural differences, and evaluate their trade-offs.

This project compares the performance of both approaches under varying levels of concurrency, using website health checking as a representative network-intensive, I/O-bound workload.

Beyond exploring Redis and Celery, this article also reflects an engineering practice I have adopted: validating architectural decisions through small-scale experiments before introducing them into a larger system. This allows me to better understand the technologies involved, identify potential limitations, and make more informed design decisions.

### Tasks
Suppose a user submits a list of 100 website URLs to a website health monitoring service. For each website, the system performs the following operations:

1. DNS resolution.
2. HTTP connectivity check.
3. HTTP response latency measurement.
4. TLS certificate inspection for HTTPS connections.
5. Health status report generation.

The top 100 domains from the Tranco ranking list are selected as the experimental workload.

Both execution models are evaluated at six concurrency levels: 1, 2, 4, 8, 16, and 32. Each configuration is tested three times, with the mean and standard deviation of the total execution time reported.

The following metrics are used for performance evaluation:

- Total execution time: the elapsed time required to complete all 100 health checks.
- Throughput: the number of completed health checks per second.
- Speedup: the ratio of sequential execution time to concurrent execution time.
- Standard deviation: the variability in execution time across repeated experiments.

To ensure a fair comparison, both execution models use the same website list, health check implementation, and timeout settings.



##  Introduction to Redis

Redis is often described as a key-value store, but it is more accurately characterized as an in-memory data structure store. What distinguishes Redis from a basic key-value store is not only where it stores data, but also how it organizes and manipulates that data.

These characteristics give Redis two fundamental advantages:

1. In-memory storage: By primarily storing data in memory rather than on disk, Redis enables low-latency data access and high throughput.

2. Data structure awareness: Rather than treating every value as an opaque object, Redis provides native commands to manipulate its supported data structures directly on the server. This makes many common operations surprisingly simple and efficient.


A conventional key-value store can also be used to implement data structures such as queues, counters, and sets. However, people may need to implement additional logic for concurrency control and data structure manipulation.

For example, inserting an element into a queue stored as a serialized list in a basic key-value store may require retrieving the entire list, modifying it locally, and writing it back to the store. In Redis, the same operation can be performed using a single atomic LPUSH command.

By providing native data structures and atomic operations, Redis reduces implementation complexity, simplifies concurrency control, and minimizes unnecessary communication between the application and the data store.

### Fundamental Data Structures and Benefits

Some of the fundamental data structures supported by Redis include:

| Data Structure | Description                                | Common Applications                    |
|----------------|--------------------------------------------|----------------------------------------|
| Strings        | Individual values, including strings and numbers | Caching, counters                |
| Lists          | Ordered sequences of elements              | Message queues                         |
| Hashes         | Collections of field-value pairs           | Object storage                         |
| Sets           | Unordered collections of unique elements   | Deduplication, membership checks       |
| Sorted Sets    | Unique elements ordered by numerical scores | Leaderboards, sliding-window rate limiting |
| Streams        | Append-oriented collections of records     | Event streaming, message processing    |


These data structures, combined with atomic commands and expiration mechanisms, make Redis suitable for several common system design applications:

- Distributed caching: storing frequently accessed data to reduce database load and response latency.
- Rate limiting: tracking the number of requests made by users within a given time interval.
- Message brokering: storing and delivering messages between producers and consumers.
- Session management: maintaining temporary user session information.



### Interaction with redis cli

Redis provides a command-line interface, "redis-cli", that allows users to interact directly with a running Redis server.

To verify the connection:


```redis
127.0.0.1:6379> PING
PONG
```


The following examples demonstrate some common Redis commands and illustrate how concisely data structures can be manipulated. Although we do not necessarily need to issue these commands directly when using higher-level libraries, understanding them can be particularly useful for inspecting the internal state of Redis. Below we use strings, lists, and sets to demonstrate the command.

At the same location of docker compose file, start the docker desktop, start redis and celery, and then access redis cli.
```
docker desktop start
docker compose up -d
docker compose exec redis redis-cli
```



#### strings
The simplest Redis operations are "SET" and "GET", which store and retrieve values associated with keys.

```redis
> SET website:google "UP"
OK

> GET website:google
"UP"
```


#### Lists


Redis lists maintain an ordered sequence of elements and support insertion and removal from both ends.

```redis
> LPUSH tasks "Task 1"
(integer) 1

> LPUSH tasks "Task 2"
(integer) 2

> LPUSH tasks "Task 3"
(integer) 3

> LRANGE tasks 0 -1
1) "Task 3"
2) "Task 2"
3) "Task 1"

```

By inserting elements at the left end and removing them from the right end, we can implement a FIFO queue.

```redis
> RPOP tasks
"Task 1"

> RPOP tasks
"Task 2"
```


#### Sets


Redis sets store unique elements without maintaining a particular order.

```redis
> SADD websites google.com github.com
(integer) 2

> SADD websites google.com
(integer) 0

> SISMEMBER websites google.com
(integer) 1
```

The second "SADD" operation does not insert a duplicate element. Sets are therefore useful for deduplication and membership checks.




## Folder Structure and Setup

The project is as follows

```
writing_system_redis/
│
├── celery_app.py             # Redis and Celery configuration
├── tasks.py                  # Celery task definitions
├── producer.py               # Submit 100 URLs
├── website_health_check.py   # Existing health check logic
├── report.py                 # Aggregate task results
├── urls.txt                  # Input URLs
├── report.json               # Final results
├── requirements.txt
└── docker-compose.yml        # Redis and Celery services

```

Before running the software, one needs to install docker desktop (Windows) and install the dependencies in requirements.txt in a virtual environment.

```
virtualenv redis-trial
pip install -r requirements.txt
```


## How a website check travels through Redis and Celery

![Redis and Celery Interaction](/assets/concurrency-exp/redis-celery-architecture.png)
When the producer submits a batch of 100 URLs, Celery creates 100 independent health check tasks and a callback task responsible for aggregating their results. Redis database 0 maintains the `website_health` task queue, while database 1 stores the task results. The below image summarizes the interaction.


### 1. Submit the Checks

The producer can submit an individual website health check using Celery's `.delay()` method.

```python
from tasks import check_url

result = check_url.delay("https://google.com", timeout=10)
print(result.id)
```

The `@app.task` decorator registers `check_url` as a Celery task, allowing it to be submitted asynchronously.

However, since our application needs to generate a report for an entire batch of websites, we use a Celery chord:

```python
def submit_batch(urls, *, timeout=10):
    checks = [check_url.s(url, timeout) for url in urls]

    if not checks:
        return generate_report.delay([])

    return chord(checks)(generate_report.s())
```

The `.s()` method creates a **task signature**, which describes a task and its arguments without immediately executing it.

A [Celery chord](https://docs.celeryq.dev/en/stable/userguide/canvas.html#chords) consists of a group of tasks followed by a callback that executes after all the tasks in the group complete successfully. In this example, `generate_report` receives the results of all 100 website checks.

This follows the **fan-out/fan-in pattern**: independent tasks are distributed for concurrent execution, and their results are subsequently aggregated.

Each website check has its own task ID. The producer receives an `AsyncResult` object associated with the report task without waiting for the batch to finish.

A simplified representation of an individual task message is shown below:

```json
{
    "id": "task-001",
    "task": "tasks.check_url",
    "args": ["https://example.com/missing", 10],
    "kwargs": {}
}
```

The actual serialized message contains additional metadata, including routing information and chord-related information.

### 2. Consume and Execute the Tasks

Celery communicates with Redis through Kombu and redis-py. The underlying Redis operations for publishing and consuming tasks can be represented approximately as follows:

```text
Producer: LPUSH website_health "<serialized task message>"
Worker:   BRPOP website_health 1
```

`LPUSH` inserts a message at the left end of the queue, while `BRPOP` removes a message from the right end. If the queue is empty, the worker waits for up to one second.

Together, these operations provide FIFO delivery within a single queue at the same priority. However, concurrent execution means that tasks may finish in a different order.

Importantly, Redis stores the task name and arguments rather than the executable Python code. The task implementation is already installed in each worker container.

Upon receiving a message, the worker deserializes it, looks up the corresponding function in its local task registry, and executes the function with the supplied arguments.

```python
@app.task
def check_url(url, timeout=10):
    return check_website(
        url,
        timeout=timeout,
        context=tls_context()
    )
```

The `check_website()` function performs the DNS, TCP, TLS, and HTTP checks for an individual website. Each worker execution slot processes one website at a time, while multiple execution slots allow health checks to run concurrently.

### 3. Store the Results and Generate the Report

After a task finishes, Celery serializes its execution result and stores it in the Redis result backend.

For example, the result of a website check that receives an HTTP 404 response may be represented by the following key-value pair.

**Key:**

```text
celery-task-meta-task-001
```

**Value (abbreviated):**

```json
{
    "status": "SUCCESS",
    "result": {
        "url": "https://example.com/missing",
        "status": "http_error",
        "http": {
            "connected": true,
            "status_code": 404,
            "latency_ms": 125.0
        }
    }
}
```

The two status fields represent different concepts. Celery's `SUCCESS` indicates that the task executed successfully and returned a result, whereas `http_error` describes the health check outcome.

Expected failures, such as DNS resolution errors and connection timeouts, are also returned as structured results so that they can be included in the final report. An unhandled task exception, however, can cause the chord to fail.

Once all health check tasks return successfully, Celery passes their results to the callback:

```python
@app.task
def generate_report(results):
    return build_report(results)
```

The callback aggregates the individual results into a dictionary containing the total number of checks, a summary, and detailed health check records. The aggregated report is then stored in the result backend.

In this project, `result_expires=86400` configures stored task results to expire after 24 hours.

### 4. Retrieve the Report

Since the producer obtains the report task ID during submission, it can retrieve the corresponding report later without resubmitting the website checks.

```python
from celery_app import app

result = app.AsyncResult(report_id)
report = result.get(timeout=1800)
```

The report can subsequently be exported to a JSON file.

```python
from pathlib import Path
from website_health_check import save_report

save_report(report, Path("report.json"))
```

Although task submission is asynchronous, calling `result.get()` blocks until the result becomes available or the specified waiting timeout is reached. Therefore, the producer can choose to retrieve the report immediately or continue performing other operations and retrieve it later.

By decoupling task submission from task execution, Redis and Celery allow the application to remain responsive while background workers process incoming tasks. This architecture also enables execution capacity to be increased independently of the producer by adding more worker execution slots or deploying workers across additional machines.



## Experiment Result and Discussion
Table 1 and 2 shows the execution time, standard deviation, throughput and speedup comparison between two modes.

**Table 1. Execution time comparison**

| Concurrency | Multithreaded (s) | Redis + Celery (s) | Faster implementation |
|------------:|------------------:|-------------------:|:----------------------|
| 1           | **32.16 ± 3.54**  | 35.26 ± 7.27       | Multithreaded         |
| 2           | 21.86 ± 14.66     | **17.67 ± 4.99**   | Redis + Celery        |
| 4           | **8.45 ± 2.01**   | 9.58 ± 3.19        | Multithreaded         |
| 8           | **3.79 ± 0.43**   | 5.03 ± 1.14        | Multithreaded         |
| 16          | **2.38 ± 0.37**   | 2.96 ± 0.64        | Multithreaded         |
| 32          | **1.71 ± 0.06**   | 2.56 ± 0.49        | Multithreaded         |


**Table 2. Throughput and speedup comparison**

| Concurrency | MT Throughput (URLs/s) | R+C Throughput (URLs/s) | MT Speedup | R+C Speedup |
|------------:|-----------------------:|------------------------:|-----------:|------------:|
| 1           | **3.14**               | 2.92                    | **1.00×**  | 0.91×       |
| 2           | 5.66                   | **5.94**                | 1.47×      | **1.82×**   |
| 4           | **12.27**              | 11.15                   | **3.81×**  | 3.36×       |
| 8           | **26.69**              | 20.60                   | **8.50×**  | 6.39×       |
| 16          | **42.75**              | 34.81                   | **13.50×** | 10.86×      |
| 32          | **58.60**              | 40.23                   | **18.82×** | 12.56×      |

MT = Multithreaded, R+C = Redis + Celery. Bold values indicate better observed performance.


The sequential implementation requires an average of 32.16 seconds to finish the 100 website health check. In the corrurency level of 32, the time duration decreased to 1.71 and 2.56 seconds for multithreaded and Redis and celery, respectively. This is time reductions aout approximately 94.7% and 92.0%. The throughput also increases wwith this trend. 

In the table, we can see that the multithreaded implementation outperformed Redis + Celery in five of the six tested concurrency levels. For this network-intensive workload on a single machine, ThreadPoolExecutor demonstrated lower execution times, higher throughput, and greater consistency at higher concurrency levels.

One possible explanation for this performance difference is the additional communication overhead introduced by the distributed task queue architecture. In the multithreaded implementation, threads operate within the same process and share the same memory space, allowing tasks and results to be exchanged directly through in-memory data structures. In comparison, Redis + Celery requires tasks and results to be serialized, transmitted through the local Docker network, and deserialized by the receiving processes.