# stanford-cs144-computer-networking-concepts-research — Collection: raw-material

> Auto-compiled by Signal-Desk Backfill Engine (`2026-12-21`) | Files: 35

## Source: `raw-material/auto-ingested/21fa-final-ans.txt`

SOURCE_URL: https://cs144.github.io/exams/21fa-final-ans.pdf

=== PAGE 1/18 ===
SUNetID:
CS144
Intro to Computer Networks
Final Exam – Thursday, December 9, 2021
Rules: 2 note pages, closed book, computers off
Your Name: Answers
SUNet ID: root @stanford.edu
In accordance with both the letter and the spirit
of the Stanford Honor Code, I neither received nor
provided any assistance on this exam.
Signature:
Check if you would like exam routed back via SCPD:
• The exam has 6 questions totaling 64 points.
• You have 90 minutes to complete them.
• Please keep your answers concise. You may lose
points for a correct answer that also includes
incorrect or irrelevant information.
• If you would like to make any additional commentary
on a multiple-choice answer, please write it below the
answer section, but nothing additional is necessary to
receive full credit.
• Please box your final answers.
1 /15
2 /11
3 /10
4 /12
5 /8
6 /8
Total /64

=== PAGE 2/18 ===
SUNetID:
I Accessing a Website
What happens when you type the URL of your favorite cat-related blog in your Web
browser and press “enter”?
Below is a template list of packets that you would observe being sent from and
received by your machine if this communication is the only one on the network
at the time.
Please (1) fill in the blanks; and (2) indicate the order of steps in which your
machine will send or receive these packets. (You should write the order as a sequence
of letters, e.g. BDECA. . . ; all letters should be listed exactly once.)
Figure 1: Image description: An illustration of some of the assumptions about the network listed
below. (No additional information relevant to the problem is in this image.)
Assumptions:
 All local caches on your machine are initially empty.
 Your device’s ARP cache — which starts out empty — is populated as in the
NetworkInterface in the lab.

=== PAGE 3/18 ===
SUNetID:
 Packets between your machine and the target Web server travel through mul-
tiple routers.
 Your device is connected to a network via an Ethernet cable and has been
assigned an IP address.
 You have a single gateway, or “first hop,” router. Its IP address is the target of
the default route, which is the only entry in your device’s routing table. Your
DNS resolver is accessible via this router.
 There are no middleboxes (intermediary devices) involved in the communica-
tion (no proxies, no NApTs, no firewalls, etc.)
 The Web server uses HTTP over TCP over IP.
 We say that a packet is “sent by X” if X originates the packet. We say that
this packet is sent “to Y” if Y is the target (final) destination of the packet.
Hint: terms that might be useful in filling in the blanks:
 DNS resolver
 Your machine (client)
 Target (cat blog) web server
 First-hop router (from your machine/the client)
1. [15 points]:
(A) A TCP segment with the SYN flag and the ACK flag set; sent by
to .
(B) A TCP segment with the SYN flag set (ACK flag not set) sent by
to .
(C) A TCP segment with the ACK flag set (SYN flag not set) sent by
to .

=== PAGE 4/18 ===
SUNetID:
(D) HTTP request(s) over an established TCP connection, asking for the con-
tent of the Web page sent by to .
(E) HTTP response(s) over an established TCP connection, containing the
contents of the Web page sent by to .
(F) A DNS request sent by to ,
requesting the (IP / Ethernet: choose one)
address of .
(G) An ARP request sent by your machine to Ethernet broadcast, requesting
the (IP / Ethernet - choose one) address of
.
(H) An ARP response sent by to your machine.
(I) A DNS response sent by to ,
providing the (IP / Ethernet - choose one) ad-
dress of .
Order of steps: (your answer here)

=== PAGE 5/18 ===
SUNetID:
Answer:
G. An ARP request sent by your machine to Ethernet broadcast, requesting the Ethernet
address of first-hop router.
H. An ARP response sent by first-hop router to your machine.
Explanation: Your machine sends an ARP request for the first-hop router. It has the IP
address of the router in its routing table, but it needs the Ethernet address. Note that,
as in your network interface lab, the router will learn your machine’s Ethernet address
when it receives this request, so it won’t have to make an ARP request later.
F. A DNS request sent by your machine to DNS resolver, requesting the IP address
of target web server.
I. A DNS response sent by DNS resolver to your machine, providing the IP address
of target web server.
Explanation: Your machine needs the IP address associated with the domain so that
it can 

## Source: `raw-material/auto-ingested/21fa-final.txt`

SOURCE_URL: https://cs144.github.io/exams/21fa-final.pdf

=== PAGE 1/18 ===
SUNetID:
CS144
Intro to Computer Networks
Final Exam – Thursday, December 9, 2021
Rules: 2 note pages, closed book, computers off
Your Name:
SUNet ID: @stanford.edu
In accordance with both the letter and the spirit
of the Stanford Honor Code, I neither received nor
provided any assistance on this exam.
Signature:
Check if you would like exam routed back via SCPD:
• The exam has 6 questions totaling 64 points.
• You have 90 minutes to complete them.
• Please keep your answers concise. You may lose
points for a correct answer that also includes
incorrect or irrelevant information.
• If you would like to make any additional commentary
on a multiple-choice answer, please write it below the
answer section, but nothing additional is necessary to
receive full credit.
• Please box your final answers.
1 /15
2 /11
3 /10
4 /12
5 /8
6 /8
Total /64

=== PAGE 2/18 ===
SUNetID:
I Accessing a Website
What happens when you type the URL of your favorite cat-related blog in your Web
browser and press “enter”?
Below is a template list of packets that you would observe being sent from and
received by your machine if this communication is the only one on the network
at the time.
Please (1) fill in the blanks; and (2) indicate the order of steps in which your
machine will send or receive these packets. (You should write the order as a sequence
of letters, e.g. BDECA. . . ; all letters should be listed exactly once.)
Figure 1: Image description: An illustration of some of the assumptions about the network listed
below. (No additional information relevant to the problem is in this image.)
Assumptions:
 All local caches on your machine are initially empty.
 Your device’s ARP cache — which starts out empty — is populated as in the
NetworkInterface in the lab.

=== PAGE 3/18 ===
SUNetID:
 Packets between your machine and the target Web server travel through mul-
tiple routers.
 Your device is connected to a network via an Ethernet cable and has been
assigned an IP address.
 You have a single gateway, or “first hop,” router. Its IP address is the target of
the default route, which is the only entry in your device’s routing table. Your
DNS resolver is accessible via this router.
 There are no middleboxes (intermediary devices) involved in the communica-
tion (no proxies, no NApTs, no firewalls, etc.)
 The Web server uses HTTP over TCP over IP.
 We say that a packet is “sent by X” if X originates the packet. We say that
this packet is sent “to Y” if Y is the target (final) destination of the packet.
Hint: terms that might be useful in filling in the blanks:
 DNS resolver
 Your machine (client)
 Target (cat blog) web server
 First-hop router (from your machine/the client)
1. [15 points]:
(A) A TCP segment with the SYN flag and the ACK flag set; sent by
to .
(B) A TCP segment with the SYN flag set (ACK flag not set) sent by
to .
(C) A TCP segment with the ACK flag set (SYN flag not set) sent by
to .

=== PAGE 4/18 ===
SUNetID:
(D) HTTP request(s) over an established TCP connection, asking for the con-
tent of the Web page sent by to .
(E) HTTP response(s) over an established TCP connection, containing the
contents of the Web page sent by to .
(F) A DNS request sent by to ,
requesting the (IP / Ethernet: choose one)
address of .
(G) An ARP request sent by your machine to Ethernet broadcast, requesting
the (IP / Ethernet - choose one) address of
.
(H) An ARP response sent by to your machine.
(I) A DNS response sent by to ,
providing the (IP / Ethernet - choose one) ad-
dress of .
Order of steps: (your answer here)

=== PAGE 5/18 ===
SUNetID:

=== PAGE 6/18 ===
SUNetID:
II Home networking
2. [11 points]:
Say you’re at home, and you connect your laptop to your home Wi-Fi network.
Running hostname -I shows you that your computer’s network interface’s IP
address is 192.168.1.10 (a “private” IPv4 address). Later, you take your laptop
to your friend’s house and connect to their home Wi-Fi network. Running the
same command shows that your computer’s network interface’s IP address is
now 10.0.0.8.
(a) What protocol is your computer using to choose its IP address on each of
these networks?
Circle the best answer.
A IP
B DHCP
C ARP
D DNS
E Bitcoin
F HTTP/3
G Zoom
(b) Which of the following are services typically provided by a “home router”?
Circle all that apply.
A IP router
B NAT
C DNS resolver
D HTTP proxy
E DHCP server
F Wi-Fi access point
G Cable/fiber modem
H SMTP serve

## Source: `raw-material/auto-ingested/21fa-midterm-ans.txt`

SOURCE_URL: https://cs144.github.io/exams/21fa-midterm-ans.pdf

=== PAGE 1/15 ===
SUNetID:
CS144
Intro to Computer Networks
Midterm Exam – Wednesday, November 3rd, 2021
Rules: 2 note pages, closed book, computers off
Your Name: Answers
SUNet ID: root @stanford.edu
In accordance with both the letter and the spirit
of the Stanford Honor Code, I neither received nor
provided any assistance on this exam.
Signature:
Check if you would like exam routed back via SCPD:
• The exam has 7 questions totaling 56 points.
• You have 90 minutes to complete them.
• Please keep your answers concise. You may lose
points for a correct answer that also includes
incorrect or irrelevant information.
• If you would like to make any additional commentary
on a multiple-choice answer, please write it below the
answer section, but nothing additional is necessary to
receive full credit.
• Please box your final answers.
1 /6
2 /6
3 /2
4 /4
5 /8
6 /12
7 /18
Total /56

=== PAGE 2/15 ===
SUNetID:
I Layers and abstraction
1. [6 points]:
Which of the following are idempotent operations? Choose all that apply.
An 
  Making a DNS request to look up the IP address corresponding to a domain
name
B Sending an HTTP POST request (a client uses a POST request to ”post”
data to a server, i.e. to submit a form, transfer money from a bank account,
write a comment on social media, etc.)
Cn 
  Sending an HTTP DELETE request (a client uses DELETE to delete a
specified resource from a server; assume that if a server receives a request
to delete a resource that does not exist, it does nothing.)
Dn 
  Inserting a specific element into a set
E Incrementing an integer variable by 8
Fn 
  Setting an integer variable to 8
Answer:
We consider an operation to be idempotent if the operation does not create a different
result if it is performed once compared with if it is performed n (n > 1) times. Note that
this includes operations that may produce different outcomes on successive executions,
as long as any difference in outcome is unrelated to the fact of the operation being
performed multiple times.
(We discussed this during lecture 3 in the context of reliability protocols.)
A few notes on (a):
 Some of you argued that (a) is not idempotent, because the IP address of
the website could change. We argue that, if the IP address of the website
changes, it has nothing to do with how many times a client made the DNS
request. In other words, reading the value of a variable is idempotent, even
if that variable is mutable and somebody else could change it. The question
is whether it matters whether the operation happens 1 or multiple times, not
about whether the operation’s return value is constant.
 Some of you argued that (a) is not idempotent because of cacheing – if a
request is made once, the response may be cached. This is a bit tricky, but we
would ultimately argue that cacheing is part of the implementation but does
not impact the result of the specific operation we are asking about, which
is ”performing a DNS request to look up the IP address corresponding
to a domain name.” The IP address part of the record is not affected by the
fact of multiple requests.

=== PAGE 3/15 ===
SUNetID:
2. [6 points]:
Your computer sends out a DNS request over an Ethernet (link layer) connec-
tion.
(a) What information is included in the first byte of the Ethernet frame’s
payload?
Circle the best answer.
A TCP port
Bn 
  IP version
C DNS transaction ID (first field of DNS request)
D UDP source port
(b) What number is in the protocol field of the IP header?
Circle the best answer.
An 
  17 (UDP)
B 53 (DNS destination port number)
C 1 (ICMP)
D 4 (IPv4)
E 144 (your favorite class)
(c) If you were to open Wireshark and examine the packet, what headers
would you observe, from outermost to innermost?
Answer:
Ethernet (or other link layer), IP, UDP, DNS
Notes:
(a) Note that the ”payload” of an Ethernet frame is whatever data is encapsulated
within the Ethernet frame – including subsequent headers.
(b) It might be helpful to look up the fields in an IPv4 header. Note that the
protocol field specifies the protocol of the next encapsulated header, after the
IP header. A receiver will examine this to determine how to interpret bytes
that come after the IP header.
(c) We also accepted TCP as a transport layer protocol, since DNS can be im-
plemented on top of TCP (though all of the DNS examples in class have run
over UDP).

=== PAGE 4/15 ===
SUNetID:
3. [2 points]:
You are an engine

## Source: `raw-material/auto-ingested/21fa-midterm.txt`

SOURCE_URL: https://cs144.github.io/exams/21fa-midterm.pdf

=== PAGE 1/15 ===
SUNetID:
CS144
Intro to Computer Networks
Midterm Exam – Wednesday, November 3rd, 2021
Rules: 2 note pages, closed book, computers off
Your Name:
SUNet ID: @stanford.edu
In accordance with both the letter and the spirit
of the Stanford Honor Code, I neither received nor
provided any assistance on this exam.
Signature:
Check if you would like exam routed back via SCPD:
• The exam has 7 questions totaling 56 points.
• You have 90 minutes to complete them.
• Please keep your answers concise. You may lose
points for a correct answer that also includes
incorrect or irrelevant information.
• If you would like to make any additional commentary
on a multiple-choice answer, please write it below the
answer section, but nothing additional is necessary to
receive full credit.
• Please box your final answers.
1 /6
2 /6
3 /2
4 /4
5 /8
6 /12
7 /18
Total /56

=== PAGE 2/15 ===
SUNetID:
I Layers and abstraction
1. [6 points]:
Which of the following are idempotent operations? Choose all that apply.
A Making a DNS request to look up the IP address corresponding to a domain
name
B Sending an HTTP POST request (a client uses a POST request to ”post”
data to a server, i.e. to submit a form, transfer money from a bank account,
write a comment on social media, etc.)
C Sending an HTTP DELETE request (a client uses DELETE to delete a
specified resource from a server; assume that if a server receives a request
to delete a resource that does not exist, it does nothing.)
D Inserting a specific element into a set
E Incrementing an integer variable by 8
F Setting an integer variable to 8

=== PAGE 3/15 ===
SUNetID:
2. [6 points]:
Your computer sends out a DNS request over an Ethernet (link layer) connec-
tion.
(a) What information is included in the first byte of the Ethernet frame’s
payload?
Circle the best answer.
A TCP port
B IP version
C DNS transaction ID (first field of DNS request)
D UDP source port
(b) What number is in the protocol field of the IP header?
Circle the best answer.
A 17 (UDP)
B 53 (DNS destination port number)
C 1 (ICMP)
D 4 (IPv4)
E 144 (your favorite class)
(c) If you were to open Wireshark and examine the packet, what headers
would you observe, from outermost to innermost?

=== PAGE 4/15 ===
SUNetID:
3. [2 points]:
You are an engineer at an Internet company, and your team decides to imple-
ment an improved, but still reliable, version of TCP. They want this imple-
mentation to exist in userspace and to be distinct from the OS-provided TCP
functionality.
Coworker A proposes implementing this using UDP sockets (i.e., ”TCP over
UDP”). This means that the program will open and write TCP segments,
including TCP headers, to a UDP socket. The OS will then encapsulate each
TCP segment within a UDP datagram before sending it out.
Coworker B argues that this will never work: “TCP and UDP are opposites.
TCP is reliable, whereas UDP is unreliable. Our program needs to open a TCP
socket if it wants to be reliable.”
Who is correct?
A Coworker A
B Coworker B

=== PAGE 5/15 ===
SUNetID:
4. [4 points]:
While watching a recorded lecture on Canvas, you open a second browser tab
to scroll through your favorite cat-related blog.
You can assume that these are the only applications connecting to the Internet
on your machine, that each tab (Canvas + cat blog) opens TCP sockets, and
that your machine has one IP address.
Given this, when a TCP segment arrives, how does the OS figure out which
application to deliver it to? (In other words, what does your OS do to make
sure that a cat doesn’t end up in your lecture video?)

=== PAGE 6/15 ===
SUNetID:
II Routing
In the diagram below, circles represent routers, lines represent links, letters are router
names, and numbers indicate link costs.
Figure 1: Image description: Graph depicting a network with 8 nodes labeled A through H. Edges
connecting nodes as follows: A to B with cost 2, A to C with cost 9, B to D with cost 7, C to D
with cost 5, D to E with cost 9, E to F with cost 1, E to G with cost 6, F to H with cost 3, G to
H with cost 4.
Throughout the following questions, you may interpret “shortest” and “longest” to
mean “lowest-cost” and “highest-cost”.
5. [8 points]:
(a) For which pair of routers is the shortest path between them the longest?
Please give your answer as a pair of router names; for example ‘A, B’.

=== PAGE 7/15 ===
SUNetID:
(b) What is the cost of this path (the shortest path between the two routers
yo

## Source: `raw-material/auto-ingested/check0.txt`

SOURCE_URL: https://cs144.github.io/assignments/check0.pdf

=== PAGE 1/12 ===
CS144: Introduction to Computer Networking Fall 2026
Lab Checkpoint 0: networking warmup
Due: Sunday, October 4, 11:59 p.m.
Welcome to CS144: Introduction to Computer Networking. In this warmup, you will set up
an installation of GNU/Linux on your computer, learn how to perform some tasks over the
Internet by hand, write a small program in C++ that fetches a Web page over the Internet,
and implement (in memory) one of the key abstractions of networking: a reliable stream of
bytes between a writer and a reader. We expect this warmup to take you between 2 and 6
hours to complete (future checkpoints will take more of your time). Three quick points about
the lab assignment:
• It’s a good idea to read the whole document before diving in!
• Over the course of this 8-part lab assignment, you’ll be building up your own imple-
mentation of a significant portion of the Internet—a router, a network interface, and
the TCP protocol (which transforms unreliable datagrams into a reliable byte stream).
Most weeks will build on work you have done previously, i.e., you are building up your
own implementation gradually over the course of the quarter, and you’ll continue to
use your work in future weeks. This makes it hard to “skip” a checkpoint.
• If you don’t meet the CS144 prerequisites, please don’t take this class yet—our teaching
staff’s resources are limited. And please use checkpoints 0 and 1 as a gauge: if you
find yourself uncomfortable with the programming in the first two checkpoints, please
consider taking CS144 in a later year after you’ve attained more comfort with
this kind of programming (perhaps after taking CS 106L, embarking on a self-directed
programming project, or otherwise building up your comfort and experience level).
• The lab documents aren’t “specifications”—meaning they’re not intended to be con-
sumed in a one-way fashion. They’re written closer to the level of detail that a software
engineer will get from a boss or client. We expect that you’ll benefit from attending the
lab sessions and asking clarifying questions if you find something to be ambiguous and
you think the answer matters. We’ll update the “lab FAQ” document on the course
website in response to late questions that need clarification.
0 Collaboration Policy
The programming assignments must be your own work: You must write all the code
you hand in for the programming assignments, except for the code that we give you as part of
the assignment. Please do not copy-and-paste code from Stack Overflow, GitHub, ChatGPT,
or other sources. If you base your own code on examples you find on the Web or elsewhere,
cite the URL in a comment in your submitted source code.
Working with others: You may not show your code to anyone else, look at anyone else’s
code for these assignments (whether human- or AI-authored), or look at solutions from
previous years. You may discuss the assignments with other students, but do not copy
anybody’s code. If you discuss an assignment with another student, please name them in a

=== PAGE 2/12 ===
CS144: Introduction to Computer Networking Fall 2026
comment in your submitted source code. Please refer to the course administrative handout
for more details, and ask on EdStem if anything is unclear. Services like GitHub Copilot or
ChatGPT should be considered to be equivalent to “a student that took CS144 in a prior
year.”
EdStem: Please feel free to ask questions on EdStem, but please don’t post any source code.
1 Set up GNU/Linux on your computer
CS144’s assignments require the GNU/Linux operating system and a recent C++ compiler
that supports the C++ 2023 standard. Please choose one of these options:
1. On an Intel/AMD PC or pre-2020 Intel Mac, install the CS144 VirtualBox
virtual-machine image (instructions at https://stanford.edu/class/cs144/vm howto/
vm-howto-image.html).
2. On a post-2020 (ARM) MacBook, install the UTM virtual machine software and
our ARM64 virtual machine image from https://stanford.edu/class/cs144/vm howto/.
3. Use a Google Cloud virtual machine (instructions at https://stanford.edu/class/cs144/
vm howto). We have applied for $50 coupons from Google and will distribute them
if/when they arrive.
4. Run Ubuntu version 26.04 yourself, or use another GNU/Linux distribution “at your
own risk,” but be aware that you may hit roadblocks along the way and will need to be
comfortable debugging them. Your code will be tested on Ubuntu 26.0

## Source: `raw-material/auto-ingested/check1.txt`

SOURCE_URL: https://cs144.github.io/assignments/check1.pdf

=== PAGE 1/8 ===
CS144: Introduction to Computer Networking Fall 2026
Lab Checkpoint 1: stitching substrings into a byte stream
Due: Sunday, October 11, 11:59 p.m.
Collaboration Policy: Same as checkpoint 0.
0 Overview
For Checkpoint 0, you used an Internet stream socket to fetch information from a website and
send an email message, using Linux’s built-in implementation of the Transmission Control
Protocol (TCP). This TCP implementation managed to produce a pair of reliable in-order
byte streams (one from you to the server, and one in the opposite direction), even though
the underlying network only delivers “best-effort” datagrams. By this we mean: short
packets of data that can be lost, reordered, altered, or duplicated. You also implemented the
byte-stream abstraction yourself, in memory within one computer. Over the coming weeks,
you’ll implement TCP yourself, to provide the byte-stream abstraction between a pair of
computers separated by an unreliable datagram network.
⋆Why am I doing this? Providing a service or an abstraction on top of a different
less-reliable service accounts for many of the interesting problems in networking. Over
the last 40 years, researchers and practitioners have figured out how to convey all kinds
of things—messaging and e-mail, hyperlinked documents, search engines, sound and
video, virtual worlds, collaborative file sharing, digital currencies—over the Internet.
TCP’s own role, providing a pair of reliable byte streams using unreliable datagrams, is
one of the classic examples of this. A reasonable view has it that TCP implementations
count as the most widely used nontrivial computer programs on the planet.
The lab assignments will ask you to build up a TCP implementation in a modular way.
Remember the ByteStream you just implemented in Checkpoint 0? In the coming labs, you’ll
end up convey two of them across the network: an “outbound” ByteStream, for data that a
local application writes to a socket and that your TCP will send to the peer, and an “inbound”
ByteStream for data coming from the peer that will be read by a local application.
This checkpoint contains a “hands-on” component and an implementation component. You
might prefer to start the implementation component before the lab session, and do the
hands-on component at the lab session. If you are a CGOE student, please use EdStem to
coordinate a time with another student to do the hands-on component.
The hands-on component involves multiple moving parts—so there might be some glitches.
Please bear with us at the lab session and we’ll do our best to get it working for everybody.
If you see an error message from the https://cs144.net website, please report it in a public
post on EdStem and we’ll take a look.

=== PAGE 2/8 ===
CS144: Introduction to Computer Networking Fall 2026
1 Getting started
Your implementation of TCP will use the same Imp library that you used in Checkpoint 0,
with additional classes and tests. To get started:
1. Make sure you have committed all your solutions to Checkpoint 0. Please don’t modify
any files outside of the src directory, or webget.cc. You may have trouble merging
the Checkpoint 1 starter code otherwise.
2. Make sure your repository is registered at https://cs144.net/lab so we can grade it.
3. While inside the repository for the lab assignments, run git fetch to retrieve the
most recent version of the lab assignments.
4. Download the starter code for Checkpoint 1 by running git merge origin/check1-startercode .
5. Make sure your build system is properly set up: cmake -S . -B build
6. Compile the source code: cmake --build build
7. Open and start editing the writeups/check1.md file. This is the template for your lab
writeup and will be included in your submission.
2 Hands-on component: a private network for the class
We’ve created a private network for the CS144 class. This will let your VM send datagrams
to and from the VMs of other students in the class. To make your VM join this network:
1. On your VM, install the “wireguard” and “apparmor-utils” packages by running
sudo apt install wireguard apparmor-utils
2. Visit https://cs144.net/wg and follow the instructions to join the CS144 private network.
3. Once you have joined the network, verify that you can connect by following the “ping”
instructions on that page (the instructions appear after you have joined the network).
4. Every time you reboot your VM, you’ll have to rejoin the ne

## Source: `raw-material/auto-ingested/check2.txt`

SOURCE_URL: https://cs144.github.io/assignments/check2.pdf

=== PAGE 1/9 ===
CS144: Introduction to Computer Networking Fall 2026
Lab Checkpoint 2: the TCP receiver
Due: Sunday, October 18, 11:59 p.m.
Collaboration Policy: Same as checkpoint 0. Please do not look at other students’ or
chatbots’ code or solutions to past versions of these assignments. Please fully disclose any
collaborators or any gray areas in your writeup—disclosure is the best policy.
0 Overview
Suggestion: read the whole lab document before implementing.
In Checkpoint 0, you implemented the abstraction of a flow-controlled byte stream (ByteStream).
And in Checkpoint 1, you created a Reassembler that accepts a sequence of substrings, all
excerpted from the same byte stream, and reassembles them back into the original stream.
These modules will prove useful in your TCP implementation, but nothing in them was
specific to the details of the Transmission Control Protocol. That changes now. In Checkpoint
2, you will implement the TCPReceiver, the part of a TCP implementation that handles the
incoming byte stream.
The TCPReceiver receives messages from the peer’s sender (via the receive() method) and
turns them into calls to a Reassembler, which eventually writes to the incoming ByteStream.
Applications read from this ByteStream, just as you did in Lab 0 by reading from the
TCPSocket.
Meanwhile, the TCPReceiver also generates messages that go back to the peer’s sender, via
the send() method. These “receiver messages” are responsible for telling the sender:
1. the index of the “first unassembled” byte, which is called the “acknowledgment number”
or “ackno.” This is the first byte that the receiver needs from the sender.
2. the available capacity in the output ByteStream. This is called the “window size”.
Together, the ackno and window size describe describes the receiver’s window: a range of
indexes that the TCP sender is allowed to send. Using the window, the receiver can control
the flow of incoming data, making the sender limit how much it sends until the receiver is
ready for more. We sometimes refer to the ackno as the “left edge” of the window (smallest
index the TCPReceiver is interested in), and the ackno + window size as the “right edge”
(just beyond the largest index the TCPReceiver is interested in).
You’ve already done most of the algorithmic work involved in implementing the TCPReceiver
when you wrote the Reassembler and ByteStream; this lab is about wiring those general
classes up to the details of TCP. The hardest part will involve thinking about how TCP will
represent each byte’s place in the stream—known as a “sequence number.”

=== PAGE 2/9 ===
CS144: Introduction to Computer Networking Fall 2026
1 Getting started
Your implementation of a TCPReceiver will use the same Imp library that you used in
Checkpoints 0 and 1, with additional classes and tests. To get started:
1. Make sure you have committed all your solutions to Checkpoint 1. Please don’t modify
any files outside the top level of the src directory, or webget.cc. You may have trouble
merging the Checkpoint 1 starter code otherwise.
2. While inside the repository for the lab assignments, run git fetch --all to retrieve
the most recent version of the lab assignment.
3. Download the starter code for Checkpoint 2 by running git merge origin/check2-startercode .
(If you have renamed the “origin” remote to be something else, you might need to use
a different name here, e.g. git merge upstream/check2-startercode .)
4. Make sure your build system is properly set up: cmake -S . -B build
• Note for arm64 (UTM) Mac users: In the past, the g++ “sanitizers” (bug
checkers) ran very slow on arm64. Imp uses these to run the tests. If you are on
an arm64 Mac, and if you are having trouble, you can configure cmake to use a
different compiler:
cmake -S . -B build -DCMAKE CXX COMPILER=clang++
5. Compile the source code: cmake --build build
6. Open and start editing the writeups/check2.md file. This is the template for your lab
writeup and will be included in your submission.
2 Checkpoint 2: The TCP Receiver
TCP is a protocol that reliably conveys a pair of flow-controlled byte streams (one in each
direction) over unreliable datagrams. Two parties, or “peers,” participate in the TCP
connection, and each peer acts as both “sender” (of its own outgoing byte stream) and
“receiver” (of an incoming byte stream) at the same time.
This week, you’ll implement the “receiver” part of TCP, responsible for receiv

## Source: `raw-material/auto-ingested/check3.txt`

SOURCE_URL: https://cs144.github.io/assignments/check3.pdf

=== PAGE 1/12 ===
CS144: Introduction to Computer Networking Fall 2026
Lab Checkpoint 3: the TCP sender
Due: Sunday, Nov. 1, 11:59 p.m.
Collaboration Policy: Same as checkpoint 0. Please do not look at other students’ code or
solutions to past versions of these assignments. Please fully disclose any collaborators or any
gray areas in your writeup—disclosure is the best policy.
0 Overview
Suggestion: read the whole lab document before implementing.
In Checkpoint 0, you implemented the abstraction of a flow-controlled byte stream (ByteStream).
In Checkpoints 1 and 2, you implemented the tools that translate from segments carried in
unreliable datagrams to an incoming byte stream: the Reassembler and TCPReceiver.
Now, in Checkpoint 3, you’ll implement the other side of the connection. The TCPSender is a
tool that translates from an outbound byte stream to segments that will become the payloads
of unreliable datagrams. This will complete your implementation of the Transmission Control
Protocol (the implementations of which are arguably the world’s most prevalent computer
program, period). You’ll use this to talk to a classmate and to peers across the Internet—real
servers that speak TCP.
1 Getting started
Your implementation of a TCPSender will use the same Imp library that you used in Check-
points 0–2, with additional classes and tests. To get started:
1. Make sure you have committed all your solutions to Checkpoint 1. Please don’t modify
any files outside the top level of the src directory, or webget.cc. You may have trouble
merging the Checkpoint 1 starter code otherwise.
2. While inside the repository for the lab assignments, run git fetch --all to retrieve
the most recent version of the lab assignment.
3. Download the starter code for Checkpoint 3 by running git merge origin/check3-startercode .
(If you have renamed the “origin” remote to be something else, you might need to use
a different name here, e.g. git merge upstream/check3-startercode .)
4. Make sure your build system is properly set up: cmake -S . -B build
5. Compile the source code: cmake --build build
6. Open and start editing the writeups/check3.md file. This is the template for your lab
writeup and will be included in your submission.

=== PAGE 2/12 ===
CS144: Introduction to Computer Networking Fall 2026
7. Reminder: please make frequent small commits in your local Git repository as you
work. If you need help to make sure you’re doing this right, please ask a classmate or
the teaching staff for help. You can use the git log command to see your Git history.
2 Checkpoint 3: The TCP Sender
TCP is a protocol that reliably conveys a pair of flow-controlled byte streams (one in each
direction) over unreliable datagrams. Two party participate in the TCP connection, and
each party is a peer of the other. Each peer acts as both “sender” (of its own outgoing
byte-stream) and “receiver” (of an incoming byte-stream) at the same time.
This week, you’ll implement the “sender” part of TCP, responsible for reading from a
ByteStream (created and written to by some sender-side application), and turning the stream
into a sequence of outgoing TCP segments. On the remote side, a TCP receiver1 transforms
those segments (those that arrive—they might not all make it) back into the original byte
stream, and sends acknowledgments and window advertisements back to the sender.
It will be your TCPSender’s responsibility to:
• Keep track of the receiver’s window (receiving incoming TCPReceiverMessages with
their acknos and window sizes)
• Fill the window when possible, by reading from the ByteStream, creating new TCP
segments (including SYN and FIN flags if needed), and sending them. The sender should
keep sending segments until either the window is full or the outbound ByteStream has
nothing more to send.
• Keep track of which segments have been sent but not yet acknowledged by the receiver—
we call these “outstanding” segments
• Re-send outstanding segments if enough time passes since they were sent, and they
haven’t been acknowledged yet
⋆Why am I doing this? The basic principle is to send whatever the receiver will allow
us to send (filling the window), and keep retransmitting until the receiver acknowledges
each segment. This is called “automatic repeat request” (ARQ). The sender divides the
byte stream up into segments and sends them, as much as the receiver’s window allows.
Thanks to your work last week, we know t
