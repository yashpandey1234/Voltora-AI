
The company: "Tata Power Delhi" (a real-life style example)

Imagine Tata Power Delhi, a company that supplies electricity to homes and shops in Delhi. It has 25,000 connections — homes, shops/offices, and farms — managed by 5 area offices (divisions). Every month, a meter reader visits each connection, notes the meter number, and the company must work out the bill.

The real problems the company was facing

1. The billing clerk's problem A clerk named Ravi used to calculate each bill by hand. For a reading of 467 units from a home connection, he added the step-wise charge, fixed charge, tax and discount in his own order. Another clerk, Priya, followed a slightly different order. Result: the same meter reading produced two different bills. And if a meter reading looked lower than the last one (the meter may have rolled over, like a car's odometer going back to zero), Ravi got confused about whether to accept it or reject it.

How MeterMind fixes this: there is only one function that calculates a bill. Whether Ravi or Priya enters the reading, a home connection using 467 units always comes to Rs 2,854.48.

2. The vigilance team's problem Suppose in one area, 5,000 readings look "suspicious" — someone's usage suddenly went up a lot. An officer named Suresh has no priority list and no time to check all of them. If he wrongly tells an honest customer (who genuinely uses more electricity, say because they bought an AC) that they are stealing power, the company's reputation is damaged and the customer may go to court.

How MeterMind fixes this: a trained machine learning model sorts these 5,000 readings into 5 groups: genuine high usage, meter needs a real reading, meter fault, possible tampering, or wrong tariff on file. It only says "possible tampering" when it is at least 60% confident, so Suresh doesn't go to the wrong house.

3. The complaint desk's problem Every day, 100+ complaints come in: "my bill is too high", "no power", "meter is broken". Staff had to open and read every single email, then decide if it was urgent.

How MeterMind fixes this: each complaint is automatically cleaned (greetings and signatures removed), its topic and urgency are identified, long conversations are summarised without inventing anything, and if a customer writes a wrong account number, the system checks it against company records and flags the mismatch.

4. The tariff rules problem The electricity regulator publishes a new tariff order every year. Suppose the 2024–25 order is out, but a connection whose billing cycle started under the 2023 order must still be billed by the 2023 rules for that period. If a customer care executive accidentally looks at the wrong (old) document, the company risks giving a legally incorrect answer.

How MeterMind fixes this: when a customer asks "why is my bill this much", the system first checks which document was actually valid for that connection type and that billing month, and answers only from that one document — never from an outdated or wrong one.

5. The customer support problem Earlier, customers had to call a helpline and wait in a long queue.

How MeterMind fixes this: an AI assistant talks directly to the customer about billing, complaints, or tariff questions — and if the matter is serious (like a theft accusation), it does not answer on its own. It pauses and waits for a human inspector's approval.

Mapping the 4 layers to this example
Layer   Real-life example at Tata Power DelhiLayer 1 — Core Billing Engine      What Ravi and Priya used to do by hand — now done by one piece of code. This is the "ground truth": the company always knows the exact bill amount.
Layer 2 — ML Detector   Suresh's priority list for suspicious readings — now built by a trained model.
Layer 3 — Smart Reading The complaint desk staff reading emails, and finding the right one of 12 tariff documents — now both automatic.
Layer 4 — AI Assistant  The customer care phone call — now a chatbot that calls in a human when needed.
End users in this example
Ravi / Priya (billing clerks): always get the correct bill.
Suresh (vigilance officer): gets a prioritised, more reliable list.
Complaint desk supervisor: gets complaints already labelled and summarised.
A Delhi household (the customer): can ask the AI assistant directly.
The inspector: approves serious cases, like a theft accusation, before the customer gets a final answer.
Metrics in this same example

When the model sorts Suresh's 5,000 readings, the company needs to know how much to trust it:

Accuracy 0.884 — out of 100 readings, it gets about 88 right.
Cross-validation 0.8924 — tested on 5 different groups of data to make sure the result isn't just luck.
Cost-based rule (cost dropped from 0.3129 to 0.3083) — because wrongly calling an honest customer (like one who just bought an AC) a thief is a far more expensive mistake than missing a faulty meter. So the model only says "possible tampering" above 60% confidence.

This matters so that when Suresh goes to check a connection in person, he visits the right house, doesn't wrongly harass an honest customer, and the company's reputation stays intact.













second layer Part A 

Flow A: Complaint Intelligence — using the Tata Power Delhi example
complaint_messages.csv (5,000 raw complaints, like "my bill is too high this month...")
        │
        ▼


Step 1 — Cleaning the complaint text

Imagine a customer, Meena, writes this email:

"Hi Team, Hope you are doing well. My bill is very high this month, please check it. Complaint ID: CMP-20394. Regards, Meena Sharma, +91-98xxxxxxx"

The clean_message() function removes:

The greeting ("Hi Team, Hope you are doing well")
The signature ("Regards, Meena Sharma, +91-98xxxxxxx")
The complaint ID ("CMP-20394") — removed on purpose, so the system doesn't cheat by learning "CMP-20394 always means a billing complaint" instead of actually learning from the real words.
Extra line breaks and spaces are tidied up.

What's left: "My bill is very high this month, please check it."

This happens to all 5,000 complaints, and even the shortest cleaned complaint is still 93 characters long — meaning no complaint ends up blank.

        │
        ▼


Step 2 — Figuring out the topic and urgency

Meena's cleaned complaint now goes to a classifier. It first applies that same cleaning itself (so that when a new customer, say Ramesh, sends a live complaint, it gets cleaned exactly the same way it was during training), then looks at words and word-pairs ("bill", "high", "check") and decides:

Category: high_bill
Urgency: routine (because there's no emergency-type language like a power cut)

This system gets the category right 93.8% of the time and the urgency right 81.5% of the time — so the grievance desk supervisor no longer has to read and label every single email by hand.

        │
        ▼


Step 3 — Checking the account number

Suppose Meena accidentally types account number "ACC-10234", but her real account is "ACC-10235". The system checks the company's register of 25,000 connections (reading it just once) and finds one of two things:

Case A: ACC-10234 doesn't exist in the register at all → an "unknown account" (probably just Meena's typo).
Case B: ACC-10234 does exist, but it belongs to a different customer (say Suresh), and Meena's own meter serial number is registered under that account → this is more serious, possibly a wiring mix-up or even theft.

This kind of mismatch was found in 1,116 out of 5,000 complaints, which helps the grievance team quickly spot which complaints have a data problem.

        │
        ▼  (a separate task happens here: reading the tone)


Step 4 — Reading the tone (this is where AI is used for the first time)

Now imagine a second complaint — Ramesh writes:

"I've had no power for three days, I've called again and again and no one responds. This is completely unacceptable!"

Here, the system asks the Gemini AI model: what's the tone of this message — calm, frustrated, or angry? The AI answers "angry", and as proof it quotes Ramesh's actual words ("this is completely unacceptable"). If the AI gives a strange or badly formatted answer, the system doesn't guess — it simply raises an error.

        │
        ▼


Step 5 — Deciding whether to escalate

Ramesh's complaint is checked against three signals:

Age: the complaint is 4 days old (older than the set limit) ✓
Urgency: it falls under "no_supply", an emergency category ✓
Tone: angry ✓

Since 2 or more of these three signals are true at the same time, the system automatically escalates Ramesh's complaint to a supervisor.

But if it were just Meena's high-bill complaint — routine, filed just yesterday, and written in a calm tone — only one signal (if any) would be true, so it would not be escalated. In a test batch, 20 complaints were checked and only 3 were escalated. If the system escalated on just one signal alone, almost half of all complaints (including every "routine" one) would get escalated, which would be the wrong behaviour.

        │  (a separate task, using similar complaint data)
        ▼


Step 6 — Summarising long conversations (no AI here)

Suppose Ramesh had a 15-message-long back-and-forth with the company — first his complaint, then a company reply, then his follow-up, and so on. The supervisor doesn't have time to read all 15 messages.

The system first splits the conversation into individual sentences, throwing out tiny fragments like a bare "Hi" or "Thanks". Then it uses a mathematical technique called attention — which was built from scratch rather than taken from a ready-made library — to decide which sentences matter most. It then picks out those important sentences and shows them to the supervisor in their exact original order, so the conversation still makes correct sense.

Result: all 600 threads were successfully summarised, and nothing new was written — everything in the summary is exactly what Ramesh or the company actually said; only the important lines were picked out.

What this example shows (plain summary)

For both Meena and Ramesh's complaints, everything that was really just counting, matching, or comparing — cleaning the text, identifying the topic, checking the account number, building the summary — was handled by plain code and trained models: fast and reliable, with nothing made up.

AI (Gemini) was used in only one place — reading Ramesh's tone, where genuine understanding was needed. And even there, the AI has to back up its answer with an actual quote, and its answer only counts as one of three signals needed to decide on escalation — the AI's judgement alone is never enough on its own.


"Attention mechanism decide karta hai ki ek lambi conversation mein kaunsa sentence sabse zyada 'important' hai, doosre sentences ke context ko dekh kar — jaise ek sentence baar-baar doosre sentences se related ho to uska score high hoga. Maine ise scratch se likha, taaki mechanism (softmax, scaling, weighted combination) poori tarah samajh sake, aur use extractive summarization ke liye reuse kiya — koi AI/LLM involve kiye bina, taaki summary mein kuch bhi invent na ho."













second layer Part B





Tata Power Delhi has 12 tariff documents — one for each year (2021-22 through 2024-25) across 3 categories (domestic, commercial, agricultural), plus 2 mid-year updates.

Step 1 — Load only the valid documents. The system reads the 12 PDFs, guided by a manifest file that states each document's valid date range (e.g., "FY2024-25-LT1, domestic, valid April 2024 to March 2025"). If a PDF can't be read properly, it raises an error instead of silently storing a blank document.

Step 2 — Break documents into chunks. Each document is split into overlapping pieces, so a rate and its condition don't get separated at a cut. Example: "Domestic consumers using 0–200 units: Rs 3/unit; above 200 units: Rs 4.5/unit" becomes one chunk, tagged with its document name, category, valid dates, and section. Result: 12 documents → 84 chunks.

Step 3 — Make chunks searchable. Each chunk is converted into numbers (an embedding) and stored in a vector database (ChromaDB). Without any extra rule, this search works purely on similarity — so if customer Meena (domestic) asks about her energy charge, she could accidentally get some commercial-category chunks too, which don't apply to her.

Step 4 — Decide which ONE document actually applies. The system works out, from Meena's category and billing month (domestic + September 2024), that exactly one document governs that period — FY2024-25-LT1. The 12 documents' date ranges never overlap or leave a gap, so there's always exactly one right answer. If Meena's billing month were something like January 2019, which no document covers, the system refuses to answer rather than guess from an outdated document.

Step 5 — Search only inside that one document. The search is now limited to just the chunks from FY2024-25-LT1 — the other 77 chunks are ignored entirely, because the filter is applied inside the database search itself, not after.

Step 6 — Let AI write the answer, but only from that data. The AI (Gemini) is given only the matching chunks and writes: "Domestic consumers pay Rs 3/unit for the first 200 units and Rs 4.5/unit beyond that, as per FY2024-25-LT1." If nothing relevant was found (like the 2019 case), the AI isn't even asked — the system returns "cannot answer" directly.

Step 7 — Double-check the AI's sources. The system verifies that any document the AI mentions in its answer was actually one of the chunks it was given. If the AI names a source it was never shown (a hallucination), the whole answer is rejected. In testing: 5 questions asked, 5 answered correctly, 0 rejected.

One-line takeaway: "The AI never decides which tariff document is correct — code always makes that decision based on dates. The AI only writes the answer in plain language from the data it's given, and code double-checks afterward that it didn't make up a source."






Layer 4: AI Assistant — Tata Power Delhi example












Customer Ramesh asks the assistant: "Why is my bill so high this month?"

Step 0 — Security checks. Before anything happens, the system confirms the request comes from the real app, Ramesh isn't spamming requests, he's logged in with a valid token, and the question format is fine. If the AI model itself were down, it would say so clearly rather than stay silent.

Step 1 — Triage. The system identifies this as a "high_bill" question with routine urgency, using the same classifiers from Layer 3. An empty question would be refused right here.

Step 2 — Plan. The AI decides it needs to look up Ramesh's reading and calculate his bill, choosing only from the 4 tools it's allowed to use — it can't invent a new one.

Step 3 — Run the tools. look_up_reading fetches Ramesh's latest reading from the database, and calculate_bill works out the exact amount using Layer 1's same pricing formula — 467 units → Rs 2,854.48. If the AI asked for a tool that didn't exist, nothing would run at all.

Step 4 — Draft the answer. The AI writes: "Your bill is higher this month because your consumption increased to 467 units, costing Rs 2,854.48." — using only what the tools returned, nothing extra.

Step 5 — Critique. A second AI check reviews the draft and can only veto it, never rewrite it. Here, it passes with no objection.

Step 6 — Approval gate (plain code, not AI). The system checks the facts: did any tool flag something legally serious, like suspected tampering? Did the critic veto? Is the draft empty? For Ramesh, his reading is "genuine high usage" — not tampering — so the gate passes.

(If this were a different customer, say Suresh, whose reading came back as "tamper suspected," the gate would block the reply immediately — regardless of how politely the AI worded it, because the gate checks the underlying fact, not the wording.)

Step 7 — Final response, or hold for a human. Since Ramesh's case passed, the AI sends the final plain-English reply right away. If it had been blocked (like Suresh's case), Ramesh would instead get a polite "your case is under review" message, the conversation would be saved, and only a human inspector could approve it — continuing from exactly where it paused, not starting over.

One-line takeaway: "The assistant answers simple questions like Ramesh's automatically, but anything sensitive, like a possible theft accusation, is caught by a code-based gate and handed to a human inspector — the AI never makes that call alone."