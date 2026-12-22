---
layout: page
title: Projects
icon: fas fa-laptop-code
order: 1
permalink: /projects/
---

A selection of projects in systems programming, networking, and applied AI.

## Systems and networking

### [Multithreaded Web Crawler]({{ '/projects/crawler/' | relative_url }})

**C++17 · Winsock2 · Concurrency**

A C++ web crawler using Winsock and a multithreaded producer-consumer architecture to process URLs concurrently and improve download throughput. Features include HTTP request handling, URL deduplication, thread synchronization, and a dedicated statistics thread for real-time performance monitoring.

### [Reliable Data Transfer Protocol]({{ '/projects/reliable-udp/' | relative_url }})

**C++17 · UDP · Sliding window**

Designed and implemented a reliable data transfer protocol over UDP, incorporating adaptive retransmission timeouts, sliding-window flow control, and fast retransmission. Achieved throughput of approximately 500 Mbps under tested network conditions.

### [Distributed Social Network Service]({{ '/projects/distributed-sns/' | relative_url }})



## Backend and applied AI

### [Essay-Grading Platform]({{ '/projects/essay-grading/' | relative_url }})

**FastAPI · PostgreSQL · React · AI APIs**

An proprietary educational assessment platform in development. Originally a desktop tool that serves 6 classes per month