---
layout: page
title: Reliable Data Transfer Protocol
permalink: /projects/reliable-udp/
published: false
---

**Stack:** C++17, UDP, Winsock2

## Overview

Implemented a sender-side reliable transport protocol over UDP with a sliding window.

## Engineering topics

- Timeout and fast retransmission
- RTT estimation and adaptive retransmission timeout
- Receiver-advertised window and throughput experiments

## Performance model

For a window-limited connection, a rough upper-bound throughput estimate is:

$$
r \approx \frac{W \cdot MSS \cdot 8}{RTT}
$$

This equation needs a math-rendering setup before it will display typeset.

## Results

Add verified benchmark plots and your discussion of experimental limitations here.
