---
title: "Computer Networking: Transport Layer Protocol (I)"
date: 2026-12-24 00:00:00 +0800
categories: [Engineering, Computer Networking]
tags: [transport-layer, tcp, udp, quic, reliable-data-transfer, network-protocols]
pin: true
math: true
mermaid: true
---

## Introduction
A transport-layer protocol provides logical communication between application processes running on different hosts. While the network layer is responsible for delivering packets to the correct host, the transport layer extends this functionality to process-to-process communication.

Depending on the protocol, the transport layer may provide the following services:
- Multiplexing and demultiplexing: Extending host-to-host delivery to process-to-process delivery.
- Error detection: Detecting bit errors in transmitted data.
- Reliable data transfer: Recovering lost or corrupted data through retransmissions.
- In-order delivery: Delivering data in its original sequence.
- Flow control: Preventing a fast sender from overwhelming a slow receiver.
- Congestion control: Adjusting the transmission rate to alleviate network congestion.
Not all transport-layer protocols support these services. For example, UDP provides best-effort delivery, whereas TCP and QUIC employ different mechanisms to achieve reliable data transfer.

## Multiplexing and Demultiplexing

### Connectionless Demultiplexing (UDP)
In connectionless demultiplexing, incoming UDP datagrams are typically directed to a socket based on a 2-tuple containing the destination IP address and destination port number. Datagrams from different source IP addresses or source ports may therefore be delivered to the same UDP socket.

![alt text](../assets/img/connectionless-demultiplexing.png){: w="500"}

### Connection-Oriented Demultiplexing (TCP)
An established TCP connection is identified by a 4-tuple consisting of the source IP address, source port number, destination IP address, and destination port number. This allows a server to maintain multiple simultaneous connections through the same local port.

![alt text](../assets/img/connection-oriented-demultiplex.png){: w="500"}

## Common Transport Layer Services

### User Datagram Protocol (UDP)
UDP was standardized in 1980 and is characterized by its simple design and minimal overhead. Its key features include:
- Best Effort service: UDP does not guarantee packet delivery, ordering, or protection against duplication.
- Connectionless communication: No transport-layer handshake is required between the sender and receiver. Each datagram is handled independently.

UDP is commonly used by applications that prioritize low latency or require greater control over their transport behavior. Examples include real-time multimedia streaming and online gaming. Protocols that commonly use UDP include DNS, DHCP, and SNMP.

The UDP segment format looks like below


```mermaid
packet-beta
    0-15: "Source Port"
    16-31: "Destination Port"
    32-47: "Length"
    48-63: "Checksum"
    64-95: "Data (variable length)"

```



The checksum is used to detect errors in transmitted datagrams. At the sender, the UDP header (with the checksum field initially set to zero), payload, and IP pseudo-header are divided into 16-bit words, with zero padding added if necessary. All words are then added together using one's complement arithmetic, in which any overflow carry is wrapped back to the least significant bit. The resulting sum is XORed with 0xFFFF and placed in the UDP checksum field.

At the receiver, the same summation is performed, including the received checksum. If the resulting sum is 0xFFFF, no error is detected. This follows from the property that a 16-bit integer added to its one's complement equals 0xFFFF. 

$$
(x \oplus \text{0xFFFF}) + x = \text{0xFFFF}
$$

The XOR operation flips every bit of the original 16-bit value. Therefore, adding a number to its one's complement always produces a value consisting entirely of ones.


#### Creating UDP Socket
The following example demonstrates how to create and use a UDP socket using the Windows Sockets API (Winsock). Note that WSAStartup() and error handling are omitted for readability.


The workflow consists of the following steps:
- Socket creation: The socket() function creates a socket with three parameters: AF_INET specifies the IPv4 address family, SOCK_DGRAM specifies a datagram-oriented socket, and IPPROTO_UDP specifies UDP as the transport protocol.
- Local endpoint configuration: Initializes a sockaddr_in structure containing the local IPv4 address and port number.
- Socket binding: The bind() function associates the socket with the specified local endpoint. Explicit binding is optional for a UDP client, as the operating system can automatically assign a local endpoint.
- Remote endpoint configuration: Specifies the destination IP address and port number.
- Sending datagrams: The sendto() function submits a UDP datagram for transmission to the specified remote endpoint.
- Receiving datagrams: The recvfrom() function retrieves a datagram from the socket's receive buffer and stores the sender's IP address and port number in the corresponding address structure.

```cpp
// Create a UDP socket.
SOCKET sock = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);

// Configure the local endpoint.
sockaddr_in local{};
local.sin_family = AF_INET;
local.sin_addr.s_addr = INADDR_ANY;
local.sin_port = htons(0);

// Bind to an automatically assigned local port.
bind(sock, (sockaddr*)&local, sizeof(local));

// Configure the remote endpoint.
sockaddr_in remote{};
remote.sin_family = AF_INET;
remote.sin_addr.s_addr = inet_addr("127.0.0.1");
remote.sin_port = htons(8080);

// Send a datagram.
const char* message = "Hello";
sendto(sock, message, 5, 0,
       (sockaddr*)&remote, sizeof(remote));

// Receive a datagram.
char buffer[1024];
sockaddr_in sender{};
int senderLen = sizeof(sender);

int received = recvfrom(sock, buffer, sizeof(buffer), 0,
                        (sockaddr*)&sender, &senderLen);

closesocket(sock);

```

### Transmission Control Protocol (TCP)
TCP is a connection-oriented transport protocol that provides reliable data transfer between application processes. It has several features:
- Reliable service: TCP uses sequence numbers, acknowledgments, checksums, and retransmissions to ensure that data is delivered reliably and in order.
- Connection-oriented: A three-way handshake is performed between the sender and receiver before data transmission begins. Both endpoints maintain connection state throughout the communication.
- Byte-stream service: TCP treats application data as a continuous stream of bytes rather than preserving individual message boundaries.
- Full-duplex communication: Both endpoints can send and receive data simultaneously.
- Flow control: Prevents a fast sender from overwhelming a slow receiver.
- Congestion control: Adjusts the transmission rate according to network conditions to mitigate congestion.

The main reason for using TCP is to achieve reliable and ordered data delivery at the expense of additional overhead and potentially higher latency compared with UDP. TCP is commonly used by applications where data integrity and completeness are important, such as web browsing, file transfers, and email. Protocols that typically utilize TCP include HTTP/1.1, HTTP/2, FTP, SMTP, and SSH.


```mermaid
packet-beta
    0-15: "Source Port"
    16-31: "Destination Port"
    32-63: "Sequence Number"
    64-95: "Acknowledgment Number"
    96-99: "Offset"
    100-103: "Reserved"
    104-111: "Flags"
    112-127: "Window Size"
    128-143: "Checksum"
    144-159: "Urgent Pointer"
    +32: "Options and Padding (0–40 bytes)"
    +32: "Application Data (variable length)"

```
The options, padding, and application data fields are variable in length. Their illustrated widths do not represent their actual sizes. The major fields are described below.

| Field | Size | Description |
|---|---|---|
| Source Port | 16 bits | Identifies the sending application endpoint. |
| Destination Port | 16 bits | Identifies the receiving application endpoint. |
| Sequence Number | 32 bits | Specifies the sequence number of the first data byte in the segment. |
| Acknowledgment Number | 32 bits | Specifies the sequence number of the next byte the receiver expects, cumulatively acknowledging all preceding bytes. |
| Data Offset | 4 bits | Specifies the TCP header length in units of 32-bit words, indicating where the application data begins. |
| Flags | 8 bits | Controls connection establishment, termination, acknowledgment, and other protocol operations. |
| Window Size | 16 bits | Advertises the receiver's available receive window for flow control. |
| Checksum | 16 bits | Detects bit errors by covering the TCP header, payload, and IP pseudo-header. |




### QUIC

QUIC is a modern transport protocol standardized in 2021 that operates on top of UDP. It is designed to provide reliable and secure communication while reducing connection establishment latency and addressing some limitations of TCP. Its key improvements over TCP include:

- Faster connection establishment:  Conventional TCP with TLS 1.3 typically requires two RTTs to establish a secure connection. QUIC combines the transport and TLS 1.3 handshakes to reduce connection establishment latency to 1 RTT. Eligible returning clients may transmit application data using 0-RTT.
- Connection migration: TCP identifies a connection using source and destination IP addresses and port numbers. Consequently, switching from Ethernet to Wi-Fi may require establishing a new connection. QUIC uses connection IDs to maintain connections even when an endpoint's IP address or port changes.
- Built-in encryption: Integrates TLS 1.3 to encrypt payloads and protect portions of packet headers. Secure communication is the focus of the protocol.
- Reduced head-of-line blocking: TCP treats transmitted data as a single ordered byte stream, meaning packet loss can delay the delivery of subsequent data. QUIC supports multiple independent streams within a single connection, allowing unaffected streams to continue delivering data even when packet loss occurs in another stream.
- User-space implementation: TCP is typically implemented in the operating system kernel. QUIC runs in user space on top of UDP, so developers can ship improvements without waiting for kernel updates.

## Principles of reliable data transfer


TCP provides reliable, in-order data delivery over an unreliable network, where packets may be corrupted, lost, duplicated, or delivered out of order. How can we achieve reliability under such conditions?

Before exploring the solution, it is useful to understand two fundamental concepts.

The first concept is the architecture of a reliable data transfer protocol. Both the sender and receiver operate above an unreliable channel, where packets may be corrupted or lost during transmission, while providing reliable data transfer services to the application layer.


![alt text](../assets/img/image.png){: w="450"}

The second is the finite state machine (FSM), which describes the behavior of both the sender and receiver. Each circle represents a state, while each arrow represents a transition between states. A transition is labeled with the event that triggers it and the actions performed in response to that event.

![alt text](../assets/img/FSM-demo.png){: w="450"}



With these concepts in mind, we can examine the evolution of the reliable data transfer (rdt) protocol, starting with an ideal channel and progressively relaxing our assumptions about its reliability. The corresponding finite state machines can be found in computer networking textbooks. When examining these diagrams, readers are encouraged to identify the changes introduced in each version and understand the problems that motivate those changes.


* rdt 1.0: Assumes a perfectly reliable underlying channel with no bit errors, packet loss, or packet reordering.

* rdt 2.0: Handles bit errors by introducing checksums, ACKs, NAKs, and retransmissions.

* rdt 2.0(b): ACKs and NAKs themselves may also become corrupted. Therefore, we introduce checksums into acknowledgment packets to detect corruption, such as `make_pkt(ACK, checksum)`.


 A problem in rdt 2.0 is that the sender cannot determine whether a data packet was successfully received when the returned ACK or NAK becomes corrupted. If the sender retransmits the packet, the receiver may deliver duplicate data to the application. Sequence numbers are therefore required in the newer protocol.


![rdt 2.0 protocol](/assets/img/rdt2-0-a-problem.png){: width="500" }


* rdt 2.1: introduce sequence numbers (0 and 1) to distinguish new packets from duplicate packets.

* rdt 2.2: Introduces a NAK-free protocol. Instead of sending a NAK, the receiver sends an ACK for last packet received correctly. An unexpected or corrupted acknowledgment causes the sender to retransmit its outstanding packet.


* rdt 3.0: Handles packet loss by introducing a countdown timer. If the sender does not receive a valid ACK before the timer expires, it retransmits the packet.

Through this progression, we can identify several fundamental mechanisms of reliable transport that are also employed by TCP: checksums, acknowledgments, sequence numbers, retransmissions, and timers.

Rdt 3.0 works, but the performance is low. Consider the graph below, and further assume the following network parameters: link transmission rate 1 Gbps, packet size 1500 bytes, and RTT 30 ms.
![Sender utilization in rdt 3.0](/assets/img/rdt3-utilization.svg){: width="500" height="412" }

 
The transmission time to the link is

$$
\frac{1500 \times 8}{10^9} = 12 \mu s
$$

The sender utilization is

$$
U_{sender} = \frac{L/R}{RTT + L/R} = \frac{0.012}{30 + 0.012} \approx 0.04 \%
$$

Despite having a 1 Gbps link, the stop-and-wait protocol achieves an effective throughput of only approximately 400 Kbps under these conditions. The sender spends most of its time waiting for acknowledgments rather than transmitting data, motivating the introduction of pipelined protocols.
Pipelining addresses the low utilization by enabling the sender to transmit multiple packets without waiting for individual acknowlegements.

With N packets, the utilization will be

$$
U_{sender} = min(1,\frac{ N \cdot L/R}{RTT + L/R}) 
$$

## Pipelined Protocol


### Go-Back-N (GBN)

rdt 3.0 is also called stop-and-wait protocol. It means that the system will advance only if the acknowledgement is received. GBN improves on this by allowing multiple packets to be in flight simultaneously.

#### sliding window

![GBN Window Description](/assets/img/GBN_window_legend.svg){: width="800" height="296" }
The sender maintains two variables:
* base: the sequence number of the oldest unacknowledged packets
* nextseqnum: the sequence number to use for the next new packet


The sequence number space can be divided into four regions:

| Sequence number range | Description |
|---|---|
| Before `base` | Packets that have been sent and acknowledged. |
| `base` to `nextseqnum - 1` | Packets that have been sent but not yet acknowledged. |
| `nextseqnum` to `base + N - 1` | Packets that are eligible for transmission but have not yet been sent. |
| `base + N` onward | Packets that cannot be transmitted until the sending window advances. |

Suppose the sequence number field contains \(k\) bits. The sending window size \(N\) in Go-Back-N must satisfy the following constraint:
$$
1 \leq N \leq 2^k - 1
$$

#### Sender behavior
![GBN Sender](/assets/img/GBN_Sender.png)

- Sending data: The sender can transmit a new packet whenever there is available space in the sending window, or it refuses new data
- Cumulative acknowledgment: ACK(n) acknowledges all packets up to and including sequence number \(n\).
- Timeout: The sender maintains a single timer associated with the oldest unacknowledged packet. Upon timeout, the sender retransmits all outstanding packets, from base to nextseqnum - 1.
- out-of-order packets: no receiver buffering, all the packets are discarded. 


#### receiver behavior

![GBN Receiver](/assets/img/GBN_receiver.svg)
- Delivering data: When the receiver receives an uncorrupted packet with the expected sequence number, it delivers the data to the application, sends an ACK, and increments the expected sequence number.
- Handling all other events: The receiver discards corrupted or out-of-order packets and resends the ACK for the highest correctly received in-order sequence number.

### Selective Repeat (SR)
Unlike Go-Back-N, Selective Repeat allows the receiver to buffer out-of-order packets and the sender to retransmit individual unacknowledged packets, avoiding unnecessary retransmissions.

#### Sender Behavior
- Sending data: The sender transmits a new packet if its sequence number falls within the sending window and starts a timer for that packet.
- Timeout(n): The sender retransmits packet \(n\) and restarts its corresponding timer.
- ACK(n): If \(n\) falls within the sending window, the sender marks packet \(n\) as acknowledged and stops its timer. If \(n\) equals send_base, the sender advances the window to the smallest unacknowledged sequence number.
#### Receiver Behavior
When an uncorrupted packet with sequence number \(n\) is received within the receiving window:
- Acknowledgment: The receiver sends ACK(n) to acknowledge the individual packet.
- Out-of-order packet: The receiver buffers the packet without delivering it to the application.
- In-order packet: The receiver delivers the packet and any consecutively buffered packets to the application, advancing rcv_base to the next unreceived sequence number.
    - If a previously acknowledged packet within the preceding receiver window is received again, the receiver resends its ACK without delivering duplicate data. Other packets are ignored.

#### Comparison with Go-Back-N
The main limitation of GBN is that a timeout triggers the retransmission of all outstanding packets in the sending window, even if some have already reached the receiver. SR addresses this inefficiency by retransmitting only individual packets whose timers expire.

However, SR introduces additional complexity: the sender must maintain a logical timer for each outstanding unacknowledged packet, and the receiver must maintain a buffer for out-of-order packets.

A summary table between GBN and SR is shown as follows.

| Feature | Go-Back-N | Selective Repeat |
|---|---|---|
| Acknowledgment | Cumulative | Individual |
| Receiver window | 1 packet | Multiple packets |
| Out-of-order buffering | No | Yes |
| Timer | One for oldest outstanding packet | One logical timer per outstanding packet |
| Retransmission | All outstanding packets upon timeout | Individual timed-out packets |
| Maximum window size | $2^k-1$ | $2^{k-1}$ |


### Conclusion
In this article, we have explored the services provided by the transport layer, the mechanisms of multiplexing and demultiplexing, and the characteristics of UDP, TCP, and QUIC. We have also examined the progressive development of reliable data transfer protocols. To address the performance limitations of the stop-and-wait protocol, we introduced two pipelined protocols: Go-Back-N and Selective Repeat.

Although TCP does not directly implement either Go-Back-N or Selective Repeat, it incorporates many of the mechanisms discussed in this article, including sliding windows, cumulative acknowledgments, sequence numbers, retransmission timers, and selective acknowledgment. TCP further employs adaptive timeout estimation, flow control, and congestion control to accommodate changing network conditions.

Understanding these fundamental mechanisms provides a foundation for exploring the mechanism of TCP in greater depth.