---
title: "Computer Networking: Application Layer Protocols"
date: 2026-12-22 00:00:00 +0800
categories: [Engineering, Computer Networking]
tags: [application-layer, http, dns, network-protocols]
pin: true
math: true
mermaid: true
---


There are two commonly used models for describing network architecture: the seven-layer OSI model and the five-layer Internet protocol stack. In this article, we will follow the five-layer model commonly used in computer networking textbooks: Application, Transport, Network, Link, and  Physical layer

We will examine the responsibilities, fundamental mechanisms, and common protocols of each layer. 

In this first article, we focus on the application layer and explore several of its most commonly used protocols.

The application layer provides network services to user applications. It defines how applications running on different hosts talk over the internet. Numerous protocols operate at the application layer. The following table summarizes some of the most commonly used protocols and their default port numbers.

| Category | Protocol | Port |
|---|---|---|
| Web | HTTP | 80 |
| Web | HTTPS | 443 |
| Web | WebSocket | 80/443|
| Name & address setup | DNS | 53 |
| Name & address setup | DHCPv4 | 67/68 |
| Email | SMTP | 25/587 |
| Email | IMAP | 143 |
| Email | POP3 | 110 |
| Transfers & remote work | FTP | 20/21 |
| Transfers & remote work | SFTP/SSH | 22 |
| Transfers & remote work | SMB | 445 |

## Protocols


In the following sections, we explore four widely used protocols: DNS, HTTP, HTTPS, and DHCP.


### DNS

A domain name is a human-readable name used to identify a network resource, whereas an IP address identifies a network interface and enables packet delivery. For example, in the URL https://www.google.com/search, the domain name is www.google.com. DNS allows applications to resolve this domain name into one or more IPv4 or IPv6 addresses.

DNS is a distributed, hierarchical naming system that primarily translates domain names into IP addresses (forward DNS). It can also resolve IP addresses to domain names (reverse DNS). When a computer needs to resolve a domain name, it first checks its local DNS cache. If the answer is unavailable, it typically sends a recursive query to a DNS resolver. If the resolver does not have a cached answer, it contacts the appropriate DNS servers to obtain the requested record.

DNS responses contain resource records of various types. The following table summarizes some of the most commonly used DNS record types.

| Record Type | Description |
|---|---|
| A | Maps a domain name to an IPv4 address. |
| AAAA | Maps a domain name to an IPv6 address. |
| CNAME | Maps an alias to another domain name. |
| PTR | Maps an IP address to a domain name for reverse DNS lookups. |
| NS | Identifies the authoritative name servers responsible for a DNS zone. |
| MX | Identifies mail servers responsible for receiving emails for a domain. |


On Linux, the dig command can be used to perform DNS queries. The following example retrieves IPv4 addresses associated with `www.google.com`.

```console
:~$ dig www.google.com

; <<>> DiG 9.18.39-0ubuntu0.22.04.8-Ubuntu <<>> www.google.com
;; global options: +cmd
;; Got answer:
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 10699
;; flags: qr rd ra; QUERY: 1, ANSWER: 8, AUTHORITY: 0, ADDITIONAL: 1

;; OPT PSEUDOSECTION:
; EDNS: version: 0, flags:; udp: 1232
;; QUESTION SECTION:
;www.google.com.                        IN      A

;; ANSWER SECTION:
www.google.com.         40      IN      A       142.251.151.119
www.google.com.         40      IN      A       142.251.157.119
www.google.com.         40      IN      A       142.251.155.119
www.google.com.         40      IN      A       142.251.150.119
www.google.com.         40      IN      A       142.251.156.119
www.google.com.         40      IN      A       142.251.154.119
www.google.com.         40      IN      A       142.251.153.119
www.google.com.         40      IN      A       142.251.152.119

;; Query time: 195 msec
;; SERVER: 10.255.255.254#53(10.255.255.254) (UDP)
;; WHEN: Tue Dec 22 13:12:37 CST 2026
;; MSG SIZE  rcvd: 185

```

In the Answer section, the left and right column is NAME, TTL, CLASS, TYPE, RDATA, respectively, with the description in the table.

| Field | Description |
|---|---|
| NAME | Name associated with the resource record |
| TTL | Remaining cache lifetime in seconds |
| CLASS | Record class, typically IN (Internet) |
| TYPE | Resource record type |
| RDATA | Data associated with the record |




###  Hypertext Transfer Protocol (HTTP) 
HTTP is an application-layer protocol that enables communication between clients and web servers through a request-response model.
When a user accesses a website, the browser generally performs the following steps, summarized in the mermaid chart. Note that TCP three-way handshake is transport layer protocol and will be discussed in the next article.

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server

    Note over C,S: TCP three-way handshake
    C->>S: SYN
    S->>C: SYN-ACK
    C->>S: ACK

    rect rgba(34, 197, 94, 0.12)
        Note over C,S: HTTP communication
        C->>S: HTTP Request
        S->>C: HTTP Response
    end
```
_Simplified HTTP communication over TCP._

- Uses DNS to resolve the domain name into an IP address.
- Establishes a connection with the server.
- Establishes a secure session if HTTPS is used.
- Sends an HTTP request.
- Receives an HTTP response.
- Processes and displays the returned content.

To observe HTTP requests and responses in practice, we can use the curl command. The -v option enables verbose mode, so we can inspect request headers, response headers, and connection diagnostics.

```bash
curl -v --http1.0 http://example.com
curl -v --http1.1 http://example.com
curl -v --http2 https://example.com
```


Note that HTTP/2 requires a curl build that supports it. 




Using the command `curl -v --http1.1 http://example.com` as example, the output is shown below. Lines beginning with > represent the HTTP request headers sent by the client, while lines beginning with < represent the HTTP response headers received from the server. Lines beginning with * provide diagnostic information generated by curl.

To better understand the HTTP exchange, we need to introduce two important concepts: HTTP methods and HTTP status codes. An HTTP method specifies the action that the client intends to perform on a resource, whereas an HTTP status code indicates the outcome of the request.

In this example, the client uses the GET method to retrieve the root resource (/), and the server returns a status code of 200 OK, indicating that the request was successful. The Allow response header indicates that the resource supports both GET and HEAD methods. The HTML document following the response headers is the response body.

```console
:~$ curl -v --http1.1 http://example.com
*   Trying 172.66.147.243:80...
* Connected to example.com (172.66.147.243) port 80 (#0)
> GET / HTTP/1.1
> Host: example.com
> User-Agent: curl/7.81.0
> Accept: */*
>
* Mark bundle as not supporting multiuse
< HTTP/1.1 200 OK
< Date: Tue, 22 Dec 2026 05:16:02 GMT
< Content-Type: text/html; charset=utf-8
< Transfer-Encoding: chunked
< Connection: keep-alive
< Server: cloudflare
< Last-Modified: Mon, 21 Dec 2026 18:01:55 GMT
< Allow: GET, HEAD
< Accept-Ranges: bytes
< Age: 13330
< cf-cache-status: HIT
< CF-RAY: a6dca6f6ab92ca04-TPE
< alt-svc: h3=":443"; ma=86400
<
<!doctype html><html lang=en> ... </html>
```

There are multiple HTTP version, with the comparison listed below

| Version | Transport | Message encoding | Major characteristic |
|---|---|---|---|
| HTTP/1.0 | TCP | Text-based | Non-persistent connections by default |
| HTTP/1.1 | TCP | Text-based | Persistent connections by default |
| HTTP/2 | TCP | Binary framing | Multiplexing and header compression |
| HTTP/3 | QUIC over UDP | Binary framing | Independent transport streams |



### Hypertext Transfer Protocol Secure (HTTPS)

HTTPS is HTTP secured by Transport Layer Security (TLS). While HTTP defines the structure and semantics of requests and responses, TLS provides confidentiality, integrity, and server authentication. TLS sits between application and transport layer. 

Compared with an unencrypted HTTP connection over TCP, an HTTPS connection introduces an additional step known as the TLS handshake.


```mermaid
---
config:
  sequence:
    mirrorActors: false
---
sequenceDiagram
    participant C as Client
    participant S as Server

    Note over C,S: TCP three-way handshake
    C->>S: SYN
    S->>C: SYN-ACK
    C->>S: ACK

    rect rgba(59, 130, 246, 0.12)
        Note over C,S: TLS 1.3 handshake
        C->>S: ClientHello + Key Share
        S->>C: ServerHello + Key Share
        S->>C: EncryptedExtensions, Certificate,<br/>CertificateVerify, Finished
        C->>S: Finished
    end

    rect rgba(34, 197, 94, 0.12)
        Note over C,S: Secure HTTP communication
        C->>S: Encrypted HTTP Request
        S->>C: Encrypted HTTP Response
    end
```
_Simplified TLS 1.3 handshake over TCP._
_Simplified TLS 1.3 handshake over TCP._


1. ClientHello: The client sends its supported TLS versions, cipher suites, random value, and ephemeral key share.
2. ServerHello: The server selects the TLS version and cipher suite, and provides its random value and key share. Both parties can then derive handshake encryption keys.
3. EncryptedExtensions: The server communicates additional negotiated connection parameters.
4. Certificate: The server provides its certificate chain, allowing the client to validate its identity and obtain its public key.
5. CertificateVerify: The server signs handshake information using its private key to prove that it possesses the key associated with the certificate.
6. Finished: Both parties send cryptographic verification messages to confirm handshake integrity and possession of the derived secrets.
7. Application Data: HTTP requests and responses are exchanged using symmetric authenticated encryption.









The below command establishes a TLS connection with example.com, retrieves its digital certificate, and converts the certificate into a human-readable format. The abbreviated output is shown.


```console
:~$ openssl s_client -connect example.com:443 \
    -servername example.com </dev/null 2>/dev/null \
    | openssl x509 -text -noout


Certificate:
    Data:
        Version: 3 (0x2)

        Signature Algorithm: ecdsa-with-SHA256

        Issuer: C = US, O = SSL Corporation,
                CN = Cloudflare TLS Issuing ECC CA 3

        Validity
            Not Before: Nov 24 23:48:34 2026 GMT
            Not After : Feb 22 23:53:08 2027 GMT

        Subject: CN = example.com

        Subject Public Key Info:
            Public Key Algorithm: id-ecPublicKey
            Public-Key: (256 bit)
            NIST CURVE: P-256

        X509v3 extensions:
            X509v3 Basic Constraints: critical
                CA:FALSE

            X509v3 Subject Alternative Name:
                DNS:example.com, DNS:*.example.com

            X509v3 Extended Key Usage:
                TLS Web Server Authentication

            X509v3 Key Usage: critical
                Digital Signature

    

```

The output displays the contents of the server's X.509 certificate, which is transmitted as part of the Certificate message during the TLS handshake. The following table summarizes its important fields and their purposes.

| Field | Example Value | Description |
|---|---|---|
| Version | X.509 v3 | Specifies the certificate format version. |
| Signature Algorithm | ECDSA with SHA-256 | Algorithm used by the CA to sign the certificate. |
| Issuer | Cloudflare TLS Issuing ECC CA 3 | Identifies the issuing certificate authority. |
| Validity | Nov 2026 – Feb 2027 | Defines the certificate's validity period. |
| Subject | `example.com` | Identifies the certificate holder. |
| Subject Public Key Info | EC, P-256 | Contains the server's public key and cryptographic parameters. |
| Basic Constraints | `CA:FALSE` | Indicates whether the certificate can act as a CA. |
| Subject Alternative Name | `example.com`, `*.example.com` | Specifies the domain names covered by the certificate. |
| Extended Key Usage | TLS Web Server Authentication | Specifies the certificate's intended purpose. |
| Key Usage | Digital Signature | Specifies permitted cryptographic operations. |
| CT Precertificate SCTs | Two SCTs | Provides signed commitments from public certificate logs. |
| Signature Value | Hexadecimal sequence | Contains the digital signature generated by the issuing CA. |

### DHCP
How does a computer obtain the network configuration necessary to connect to the Internet? One common mechanism is the Dynamic Host Configuration Protocol (DHCP).

DHCP automatically assigns network configuration parameters to a client, including its IP address, subnet mask, default gateway, DNS server, and lease duration.
The DHCP process can be described using four steps, collectively known as DORA: Discover, Offer, Request, and Acknowledgment.



```mermaid
sequenceDiagram
    participant C as DHCP Client
    participant S as DHCP Server

    C->>S: DHCP Discover (Broadcast)
    Note over C,S: Are there any DHCP servers available?

    S->>C: DHCP Offer
    Note over C,S: Here is an available IP address

    C->>S: DHCP Request (Broadcast)
    Note over C,S: I would like to use this IP address

    S->>C: DHCP ACK
    Note over C,S: IP address assignment confirmed

    Note over C: Configure network interface
```
_DHCP address acquisition through the DORA process._


- Discover: Since the client initially has no assigned IP address and does not know the DHCP server's address, it broadcasts a DHCP Discover message to locate available DHCP servers.

- Offer: Upon receiving the Discover message, a DHCP server responds with a DHCP Offer message containing an available IP address and other network configuration parameters.

- Request: The client selects one of the received offers and broadcasts a DHCP Request message, indicating which IP address and DHCP server it has selected. This also informs other DHCP servers that their offers have not been accepted.

- Acknowledgment (ACK): The selected DHCP server sends a DHCP ACK message, confirming the IP address assignment and its lease duration. The client can then configure its network interface and begin communicating after any necessary address conflict checks.





To observe the DHCP process in action, follow these steps:

1. Open Wireshark, start capturing packets on your active network interface, and apply the display filter dhcp.

2. Open Windows Command Prompt as an administrator. Release the current IP address using ipconfig /release, and then request a new IP address using ipconfig /renew. Note that releasing the IP address will temporarily disconnect your computer from the network.

3. After executing the renewal command, you should typically observe the four messages of the DHCP process—Discover, Offer, Request, and ACK—in Wireshark's packet list. You can examine each packet to better understand how the client and server exchange network configuration information.


## Summary
In this section, we have explored four common application-layer protocols: DNS, HTTP, HTTPS, and DHCP. Each serves a distinct purpose, from resolving domain names and exchanging web content to securing communication and automatically configuring network parameters.

Together, these protocols provide essential services that enable devices to communicate over the Internet. In the next section, we will explore the transport layer and examine how data is delivered between applications running on different hosts.