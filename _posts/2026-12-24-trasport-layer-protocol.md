---
title: "Computer Networking: Tranport Layer Protocols"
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
A UDP socket usually identifies the incoming datagrams using 2 tuples: (destination IP address, destination IP port)

![alt text](../assets/img/connectionless-demultiplexing.png)

### Connection-Oriented Demultiplexing (TCP)
The TCP socket is identified by 4-tuple. (source IP address, Source Port number, Destination IP address, and Destination Port Number)

![alt text](../assets/img/connection-oriented-demultiplex.png)

## Common Transport Layer Services

### User Datagram Protocol (UDP)
UDP was first standardized in 1980 and is characterized by its simple design and minimal overhead. It has several features
- Best Effort service: this means that the UDP segments might be loss or corrputed, or it might arrive out of order
- Connecitonless: There is no handshake happening betweent the UDP sender and receiver. Also, each segments is handled independently from others.

The reasons of using UDP is that they want achieve the low latency in exchange of the properties that TCP usually has. THe application is usually for real time activities like multimedia streaming and online gaming. THe protocols that utilizes UDP include DNS, DHCP, SNMP, etc.

The UDP segment format looks like below


```mermaid
packet-beta
    0-15: "Source Port"
    16-31: "Destination Port"
    32-47: "Length"
    48-63: "Checksum"
    64-95: "Data (variable length)"

```



The checksum is used to detect errors in transmitted segments. At the sender, the input is divided into 16-bit words and padded with zeros to a 2-byte boundary if necessary. All words are then added together using one's complement arithmetic, in which any overflow carry is wrapped back to the least significant bit. The resulting sum is XORed with 0xFFFF and placed in the UDP checksum field.

At the receiver, the same summation is performed, including the received checksum. If the resulting sum is 0xFFFF, no error is detected. This follows from the property that a 16-bit integer added to its one's complement equals 0xFFFF. 

$$
(x \oplus \text{0xFFFF}) + x = \text{0xFFFF}
$$

The $\oplus$ part flips every bit, so adding the original number is always 0xffff


```cpp

#include <cstdint>
#include <cstddef>

uint16_t checksum(const uint8_t* buf, size_t len)
{
    uint32_t sum = 0;

    // Add all 16-bit words
    while (len >= 2) {
        uint16_t word = (uint16_t(buf[0]) << 8) | buf[1];

        sum += word;
        buf += 2;
        len -= 2;

        // Wrap the overflow carry
        sum = (sum & 0xFFFF) + (sum >> 16);
    }

    // Pad the remaining byte with zeros if necessary
    if (len == 1) {
        sum += uint16_t(buf[0]) << 8;
    }

    // Fold any remaining carry
    while (sum >> 16) {
        sum = (sum & 0xFFFF) + (sum >> 16);
    }

    // Take the one's complement
    return static_cast<uint16_t>(sum ^ 0xFFFF);
}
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
Note that the last two lines are has flexible length and is not necessary 32 bytes.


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




### Quick UDP Internet Connection (QUIC)

QUIC is a modern transport protocol standardized in 2021 that operates on top of UDP. It is designed to provide reliable and secure communication while reducing connection establishment latency and addressing some limitations of TCP. Its key improvements over TCP include:

- Faster connection establishment: Combines the transport and TLS 1.3 handshakes, reducing connection establishment latency from typically 2 RTTs to 1 RTT. Previously connected clients may send data using 0-RTT.
- Connection migration: TCP identifies a connection using source and destination IP addresses and port numbers. Consequently, switching from Ethernet to Wi-Fi may require establishing a new connection. QUIC uses connection IDs to maintain connections even when an endpoint's IP address or port changes.
- Built-in encryption: Integrates TLS 1.3 to encrypt payloads and protect portions of packet headers. Secure communication is the focus of the protocol.
- Reduced head-of-line blocking: TCP treats transmitted data as a single ordered byte stream, meaning packet loss can delay the delivery of subsequent data. QUIC supports multiple independent streams within a single connection, allowing unaffected streams to continue delivering data even when packet loss occurs in another stream.
- User-space implementation: TCP is typically implemented in the operating system kernel. QUIC runs in user space on top of UDP, so developers can ship improvements without waiting for kernel updates.

## Principles of reliable data transfer


TCP provides reliable, in-order data delivery over an unreliable network, where packets may be corrupted, lost, duplicated, or delivered out of order. How can we achieve reliability under such conditions?

Before exploring the solution, it is useful to understand two fundamental concepts.

The first is the architecture of a reliable data transfer protocol. Both the sender and receiver operate above an unreliable channel while providing reliable data transfer services to the application layer.


![alt text](../assets/img/image.png)

The second is the finite state machine (FSM), which describes the behavior of both the sender and receiver. Each circle represents a state, while each arrow represents a transition between states. A transition is labeled with the event that triggers it and the actions performed in response to that event.

![alt text](../assets/img/FSM-demo.png)



With these concepts in mind, we can examine the evolution of the reliable data transfer (rdt) protocol, starting with an ideal channel and progressively relaxing our assumptions about its reliability. The key mechanisms introduced in each version are summarized below.


* rdt 1.0: Assumes a perfectly reliable underlying channel with no bit errors, packet loss, or packet reordering.

* rdt 2.0: Handles bit errors by introducing checksums, ACKs, NAKs, and retransmissions.

* rdt 2.0(b): ACKs and NAKs themselves may also become corrupted. Therefore, we introduce checksums into acknowledgment packets to detect corruption, such as `make_pkt(ACK, checksum)`.



There are two problems in rdt 2.0. When the data is sent to the application, the ACK returned to the host might be lost. After timeout, the host will send another packet again, but this time the destination don't have any method to differentiate the packets, so the duplicate packets get delivered. 


![alt text](../assets/img/rdt2.0(a).png)


* rdt 2.1: introduce sequence numbers (0 and 1) to distinguish new packets from duplicate packets.

* rdt 2.2: Introduces a NAK-free protocol. Instead of sending NAKs, the receiver sends an ACK for last packet received correctly. The duplicate ACK received will teigger the retransmissions. 


* rdt 3.0: Handles packet loss by introducing a countdown timer. If the sender does not receive a valid ACK before the timer expires, it retransmits the packet.

Through this progression, we can identify several fundamental mechanisms of reliable transport that are also employed by TCP: checksums, acknowledgments, sequence numbers, retransmissions, and timers.

Rdt 3.0 works, but the performance is low. Consider the graph below, and further assume the following network parameters: link transmission rate 1 Gbps, packet size 1500 bytes, and RTT 30 ms.
![Sender utilization in rdt 3.0](/assets/img/rdt3-utilization.svg)

 
The transmission time to the link is
$$
\frac{1500 \times 8}{10^9} = 12 \mu s
$$

The sender utilization is
$$
U_{sender} = \frac{L/R}{RTT + L/R} = \frac{0.012}{30 + 0.012} \approx 0.04 \%
$$

Pipelining addresses the low utilization by enabling the sender to transmit multiple packets without waiting for individual acknowlegements.

With N packets, the utilization will be

$$
U_{sender} = min(1,\frac{ N \cdot L/R}{RTT + L/R}) 
$$

## Pipelining Protocol


### Go Back N (GBN)

rdt 3.0 is also called stop-and-wait protocol. It means that the system will advance only if the acknowledgement is received. GBN improves on this by allowing multiple packets to be in flight simultaneously.

#### sliding window

![GBN Window Description](/assets/img/GBN_window_legend.svg)

The sender maintain two variables:
* base: the sequence number of the oldest unacknowledged packets
* newxtseqnum: the sequence number to use for the next new packet


The sequence number space can be divided into four regions.

Before base: Packet already set & acknowledges
base ~ nextseqnum - 1: Packet sents but not yet acknoledged
nextseqnum ~ base + N  - 1: Packet available for transmission but not yet sent
base + N onwards: Packet that can't be transmitted until window advances
Suppose that a sequence number field contains k-bit, the number of packets inside the window can be smaller than 2^k - 1.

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
