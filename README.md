# A funnel you can measure, on channels you cannot

Most conversion reporting rests on a single field recorded once, at the moment a
lead is created, from a short picklist. Everything on the inbound link, every
campaign parameter, is discarded at that point and never recovered.

The funnel built on top is usually fine. The channel breakdown built on top is
usually wrong, and wrong in a way that survives review, because the numbers
still add up and the ranking still looks sensible.

This project builds a funnel where the true arrival channel is known, records it
the way a CRM would, and then measures exactly which conclusions survive and
which do not.

> **The data here is generated.** `generate_data.py` writes it from a fixed seed.
> `true_channel` exists only so the cost of the recording loss can be measured.
> In a real system that column does not exist, which is the point. No real
> organisation or person is represented.

---

## 1. The funnel itself is fine

40,000 enquiries over six months.

![Funnel](charts/funnel.png)

| Stage | Reached | Of all leads | Of previous stage |
|---|---:|---:|---:|
| Lead created | 40,000 | 100% | — |
| Contacted | 27,487 | 68.7% | 68.7% |
| Triaged | 16,063 | 40.2% | 58.4% |
| Booked | 8,952 | 22.4% | 55.7% |
| Attended | 7,428 | 18.6% | 83.0% |
| Paid | 6,978 | 17.4% | 93.9% |

**No attribution is needed for any of this**, and it is where the money is. Two
stages lose over 40% each, triage and booking, and together they account for
most of the loss in the funnel. Once someone attends, 94% pay.

This part of the analysis is safe. Everything below it is not.

---

## 2. How much can be attributed at all

| | Leads | Share of leads | Paid | Share of paid |
|---|---:|---:|---:|---:|
| Source recorded | 33,455 | 83.6% | 6,803 | **97.5%** |
| No source recorded | 6,545 | 16.4% | 175 | 2.5% |

16.4% of leads carry no source at all. That sounds like the headline risk and it
is not, because those leads are 94.4% webinar registrations, which convert at
under 1%. They are a sixth of the volume and a fortieth of the outcome.

**This is worth stating before anything else, because it bounds the damage in
the right direction.** An unattributable block that converts at nothing costs
very little. The same block converting at 30% would invalidate the whole
breakdown. Which one you have is a question, not an assumption.

---

## 3. The league table, reported and actual

![Reported against actual](charts/ranking.png)

| As reported | Conv. | | Actually | Conv. |
|---|---:|---|---|---:|
| Referral | 52.44% | | Referral | 52.72% |
| Organic Search | 30.92% | | **Paid search, Bing** | **39.12%** |
| Email Campaign | 24.51% | | Organic search | 30.92% |
| Google AdWords | 24.50% | | Email | 24.67% |
| Direct | 22.01% | | Paid search, Google | 21.05% |
| (not recorded) | 2.67% | | Direct | 11.23% |
| Webinar | 0.77% | | Webinar | 0.74% |

**The second-best channel in the business does not appear in the reported view
at all.** Bing paid search converts at 39.1%, nearly double Google's 21.1%, and
the picklist has one entry for paid search, so Bing is written down as "Google
AdWords". The blended 24.5% is the only thing anyone sees. There is no filter,
no drill-down and no caveat that recovers it, because the distinction was never
recorded.

---

## 4. What each reported value is actually made of

| Reported as | Really | Leads | Share |
|---|---|---:|---:|
| Google AdWords | Paid search, Google | 6,778 | 81.0% |
| | **Paid search, Bing** | **1,595** | **19.0%** |
| Direct | **Email** | **6,184** | **80.0%** |
| | Direct | 1,550 | 20.0% |
| (not recorded) | Webinar | 6,181 | 94.4% |
| | Organic search | 302 | 4.6% |
| | Referral | 62 | 0.9% |
| Email Campaign | Email | 1,432 | 100% |

Two things fall out of this.

**"Direct" is mostly email.** Four fifths of it. Real direct traffic converts at
11.2%, email at 24.7%, and the reported "Direct" figure of 22.0% is a blend that
describes neither. Anyone reading it concludes that people who arrive with no
referrer are twice as good as they are.

**Email volume is understated by a factor of 5.3.** 7,616 leads really arrived
through email; 1,432 were recorded as such, because only the minority of email
links carried tracking. A channel judged on 1,432 leads when it delivered 7,616
will be funded as if it were a fifth of its real size.

| True channel | Leads | Actual conv. | Reported as | Out by |
|---|---:|---:|---:|---:|
| Paid search, Bing | 1,595 | 39.12% | 24.50% | **+14.6 pts** |
| Direct | 1,550 | 11.23% | 22.01% | **−10.8 pts** |
| Paid search, Google | 6,778 | 21.05% | 24.50% | −3.5 pts |
| Email | 7,616 | 24.67% | 22.48% | +2.2 pts |
| Referral | 2,007 | 52.72% | 50.90% | +1.8 pts |
| Organic search | 5,515 | 30.92% | 29.37% | +1.5 pts |
| Webinar | 14,939 | 0.74% | 1.56% | −0.8 pts |

---

## 5. What can still be concluded

This is the part that matters, because "the attribution is broken" is not an
answer anyone can act on. Four conclusions survive and three do not.

**Safe to say:**

- **The funnel shape.** Triage and booking each lose over 40%, and that is
  measured on every lead regardless of source.
- **Referral is the best channel**, at 52.7%. It is recorded cleanly, 97% of the
  time, with nothing else collapsed into it.
- **Webinar is a volume channel and not a conversion one.** 37% of all leads,
  0.74% of them pay. The unrecorded block is 94% webinar, so including it makes
  this conclusion stronger, not weaker.
- **Organic search genuinely converts at about 31%**, for the same reason as
  referral: the value is clean.

**Not safe to say, and worth saying so out loud:**

- **Anything comparing search engines.** They share one picklist value.
- **Anything about direct traffic.** The value is four fifths email.
- **Anything about email's size.** Understated five-fold, and the understatement
  is not even, because it depends which links happened to be tagged.

**The fix is not an analysis.** No query recovers a parameter that was never
written down. It is a change at lead creation: capture the campaign parameters
on the inbound link and store them beside the picklist value rather than instead
of it. Everything above is the argument for making that change, and the cost of
not making it is a paid channel converting at 39% that nobody can see.

---

## Running it

```bash
python3 generate_data.py     # writes data/leads.csv from a fixed seed
python3 run_analysis.py      # loads into SQLite, runs analysis.sql, writes charts
```

| File | What it is |
|---|---|
| `generate_data.py` | Builds leads with a true channel and a recorded one that loses information |
| `analysis.sql` | The funnel, the coverage test, both league tables and the damage summary |
| `run_analysis.py` | Loads with explicit types, runs the SQL, draws the charts |
| `results.txt` | Output of the last run |

---

## One limitation I would raise before anyone acted on this

**Last touch is still last touch.** Even with every parameter captured, a single
field records one moment in a journey that usually has several. Someone who
reads an email, searches the brand name a week later and then clicks a paid ad
is recorded as paid search, and the paid ad gets credit for demand the email
created. Fixing the capture would make the channel breakdown *accurate*. It
would not make it *causal*, and the difference matters as soon as anyone starts
moving budget on the strength of it.
