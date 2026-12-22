---
layout: page
title: Projects
icon: fas fa-laptop-code
order: 1
permalink: /projects/
---

A selection of projects in systems programming, networking, and applied AI.

*Project documentation coming soon.*

## Systems and networking

<!-- ### [Multithreaded Web Crawler]({{ '/projects/crawler/' | relative_url }}) -->
### Multithreaded Web Crawler 


**C++17 · Winsock · Concurrency**

A C++ web crawler using Winsock and a multithreaded producer-consumer architecture to process URLs concurrently and improve download throughput. Features include HTTP request handling, URL deduplication, thread synchronization, and a dedicated statistics thread for real-time performance monitoring.

<!-- ### [Reliable Data Transfer Protocol]({{ '/projects/reliable-udp/' | relative_url }}) -->

### Reliable Data Transfer Protocol
**C++17 · Winsock · UDP · Sliding Window · RTT Estimation**

Designed and implemented a reliable data transfer protocol over UDP, incorporating adaptive retransmission timeouts, sliding-window flow control, and fast retransmission. Achieved throughput of approximately 500 Mbps under tested network conditions.

<!-- ### [Distributed Social Network Service]({{ '/projects/distributed-sns/' | relative_url }}) -->



## Backend and Applied AI
<!-- 
### [Essay-Grading Platform]({{ '/projects/essay-grading/' | relative_url }}) -->


### Distributed Social Network Service
**C++ · gRPC · RabbitMQ · Docker**

A distributed social networking service built around a central coordinator, multiple server clusters, and cross-cluster synchronizers. To improve fault tolerance, the system implements heartbeat-based liveness detection to monitor server availability. When a server fails, the coordinator redirects affected clients to an available server, enabling transparent failover and maintaining service availability.

### Essay-Grading Platform
**FastAPI · PostgreSQL · React · AI APIs**

Originally developed as a desktop tool to automate the essay grading workflow, the application currently supports six classes each month. It is now being expanded into a proprietary educational assessment platform designed to streamline key stages of the assessment process.