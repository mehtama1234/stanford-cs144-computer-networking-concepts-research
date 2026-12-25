# Expiring Soft-State Address Resolution Bridges Global IP Routing and Single-Hop Ethernet Frames

> **Domain:** `stanford-cs144-computer-networking-concepts-research` · **Theme 6** · **Fundamental Limit:** `information`
> `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

## Provenance & Verified Local Sources
- `raw-material/auto-ingested/check5.txt` (CS144 Lab Checkpoint 5: *Down the stack — the network interface*)
- `raw-material/auto-ingested/21fa-final-ans.txt` (CS144 Fall 2021 Final Exam Answers — Q1 *Accessing a Website*, Q2 *Home networking*)
- `raw-material/auto-ingested/sp23-final-ans.txt` (CS144 Spring 2023 Final Exam Answers — Q1 *Applications* protocol sequence, Q10 *Elasticity Buffers*)

---

## Why Must a Host Broadcast Locally Before Any Internet Packet Can Leave the Wire?
An Internet host or router operates across two distinct addressing layers (`check5.txt`, pp. 1–3):
- **Internet layer (IP)**: Global 32-bit IPv4 datagrams that travel end-to-end across multiple hops around the world.
- **Link layer (Ethernet)**: Local Ethernet frames that travel exactly **one hop** over a physical or virtual link (such as `eth0`, `eth1`, `wlan0`, or a Linux TAP device).

CS144 contrasts three encapsulation boundaries (`check5.txt`, pp. 1–3):
1. **TCP-in-UDP-in-IP** (`UDPSocket`): The operating system core writes UDP, IP, and Ethernet headers and enforces port/address isolation between applications.
2. **TCP-in-IP** (Linux `TUN` device): The application constructs full IP datagrams; the operating system core resolves next-hop Ethernet addresses and sends Ethernet frames.
3. **TCP-in-IP-in-Ethernet** (Linux `TAP` device): The application itself implements the **NetworkInterface**, translating outbound IP datagrams into raw Ethernet frames and parsing inbound Ethernet frames back into IP datagrams.

Crucially, the exact same `NetworkInterface` abstraction sits at the bottom of a host's TCP/IP stack (underneath `TCPConnection`) AND inside every port of an IP router (`check5.txt`, Figure 1, p. 2).

---

## 2. Ultimate Destination vs. Next-Hop Address
A frequent conceptual error highlighted in `check5.txt` (footnote 1, p. 4) is confusing the **ultimate destination IP** inside the IP datagram header with the **next-hop IP** passed to `NetworkInterface::send_datagram(dgram, next_hop)`.
- The IP header carries the final destination (e.g., a remote web server).
- The `NetworkInterface` cares *only* about the `next_hop` IP address (e.g., the local first-hop default router) because Ethernet frames only cross a single link.

This ordering is tested directly in `21fa-final-ans.txt` (Q1, pp. 2–5) and `sp23-final-ans.txt` (Q1, pp. 2–3): when all caches are cold and a user visits a website, the machine's **very first packets** on the wire (after DHCP configures its IP, default router IP, and DNS server IP) are an **ARP broadcast request** (`G`) asking for the Ethernet address of the first-hop router and the router's **ARP reply** (`H`)—*before* DNS (`F`, `I`), TCP SYN/SYN-ACK/ACK (`B`, `A`, `C`), or HTTP (`D`, `E`) can even leave the local link.

---

## 3. Address Resolution Protocol (ARP) as Expiring Soft State
In Checkpoint 5, `NetworkInterface` maintains an IP-to-Ethernet mapping cache as **soft state**: it speeds up forwarding, but if the interface restarts or the mapping expires, the mapping is regenerated automatically without breaking correctness (`check5.txt`, pp. 3–4).

The three methods of `NetworkInterface` specify the exact state machine (`check5.txt`, pp. 4–5):

1. **`send_datagram(InternetDatagram dgram, const Address &next_hop)`**:
   - **Cache hit**: If the Ethernet address for `next_hop` is already cached and unexpired, immediately wrap the serialized IPv4 datagram in an Ethernet frame (`type = EthernetHeader::TYPE_IPv4`) and call `transmit()`.
   - **Cache miss**: Queue the datagram waiting for `next_hop`. If no ARP request for that same IP was sent within the last **5 seconds**, broadcast an ARP request (`EthernetHeader::TYPE_ARP`) to the Ethernet broadcast address asking who owns `next_hop`.
   - **Rate-limit throttling**: If an ARP request for `next_hop` was already sent within the last 5 seconds, do **not** send a duplicate request—simply queue the datagram and wait for the reply.
   - **Pending queue expiration**: Per `check5.txt` Q&A (p. 5), the interface should not hold queued datagrams beyond the 5-second ARP retry window if no reply ever arrives.

2. **`recv_frame(const EthernetFrame &frame)`**:
   - **Destination filtering**: Ignore any frame whose destination Ethernet address is neither our own `ethernet_address_` nor the Ethernet broadcast address.
   - **IPv4 payload (`TYPE_IPv4`)**: Parse as `InternetDatagram`; if valid, push onto `datagrams_received_`.
   - **ARP payload (`TYPE_ARP`)**: Parse as `ARPMessage`. If valid:
     - **Passive & active learning**: Record the sender's `(sender_ip_address -> sender_ethernet_address)` mapping with a **30-second TTL** from **both** ARP requests and ARP replies. As `21fa-final-ans.txt` (Q1, p. 5) notes, this lets the first-hop router learn the client's MAC address directly from the client's ARP request, eliminating a second ARP round-trip.
     - **Queue flush**: Immediately transmit any queued IP datagrams waiting on that newly learned IP address.
     - **Reply if targeted**: If the ARP message is a request (`OPCODE_REQUEST`) asking for our own IP address, transmit a unicast ARP reply (`OPCODE_REPLY`) back to the requester.

3. **`tick(const size_t ms_since_last_tick)`**:
   - Advance the internal clock and evict any IP-to-Ethernet cache entries older than **30 seconds** (and expire stale pending ARP request timers / queued datagrams past the 5-second window).

---

## 4. Lower-Layer Physical Context: Framing & Clock Mismatch
Below Ethernet framing, physical links also face timing and noise limits tested in CS144 exams:
- **Elasticity buffers** (`sp23-final-ans.txt`, Q10, pp. 13–15): When a sender's clock (`r_sender`) runs slightly faster than a receiver's clock (`r_receiver`), the receiver buffers incoming bytes starting playback at half-full (`B/2`) and drains excess bytes during the inter-packet gap `p` between frames of size `MTU`.
- **Shannon capacity** (`21fa-final-ans.txt`, Q6, pp. 17–18): `C = W log2(1 + S/N)`, showing that link rate depends on channel bandwidth `W` (not carrier frequency) and signal-to-noise ratio `S/N`.

---

## 5. Fundamental Limit: Missing Local Information (`information`)
ARP and `NetworkInterface` bottom out in the **`information`** limit:
- A host or router knows the logical next-hop IP address from its routing table, but IP addresses are hierarchically assigned for global routing and carry **zero bits of information** about which physical network card (48-bit MAC address) currently holds that IP on the local Ethernet segment.
- Without querying the local broadcast domain, the interface cannot construct a valid single-hop Ethernet header.
- Caching learned mappings for 30 seconds avoids paying a broadcast-and-wait information tax on every packet, while expiring the cache as soft state ensures that stale information (e.g., after a hardware swap or DHCP reassignment) is automatically refreshed rather than causing permanent blackholes.
- Throttling ARP broadcasts to once per 5 seconds per IP prevents bursts of outbound packets for an unknown next hop from turning an information miss into a broadcast storm.

---

## 6. Deterministic Verification Hook
Implemented in `labs/lab06_arp_network_interface.py`: deterministically simulates the Checkpoint 5 `NetworkInterface` state machine, verifying 5-second ARP request rate-limit throttling under bursty traffic, pending datagram queueing and flush upon ARP reply, passive learning from inbound ARP requests, and 30-second soft-state cache expiration.
