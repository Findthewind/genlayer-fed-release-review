# Federal Reserve Release Review

This GenLayer Intelligent Contract classifies an official Federal Reserve publication as a federal funds rate decision, official remarks, or another release. It records one verbatim excerpt supporting the classification. An alerting service can read the classification before labeling a headline as a policy decision.

The contract accepts canonical release, speech, and testimony URLs on the Federal Reserve website. The leader obtains the page text and proposes a classification with an excerpt. A validator fetches the source independently, checks that the proposed excerpt appears in its copy, and runs the classification again. Agreement requires a matching category. An invalid answer or missing excerpt cannot create a review.

## Reproduce in GenLayer Studio

1. In [GenLayer Studio](https://studio.genlayer.com/), open the contract editor and load `contracts/fed_release_review.py`. Deploy `FedReleaseReview` with no constructor arguments.
2. Call `review` with one of the URLs in the table. Wait for successful finalization, then call the read-only method `get_review` with the same URL. It returns the JSON record, or an empty string when there is no finalized record in the state.
3. Repeat for the second URL. For a contribution, select the network required by the portal and record the contract address and transaction hashes from that network.

| Publication | Expected label |
| --- | --- |
| [September 16, 2026 FOMC statement](https://www.federalreserve.gov/newsevents/pressreleases/monetary20260916a.htm) | `fomc_rate_decision` |
| [November 25, 2026 speech by Michelle Bowman](https://www.federalreserve.gov/newsevents/speech/bowman20261125a.htm) | `official_remarks` |

Document wording and public web access can change. Check that the excerpt is present on the source page, and use finalized transactions when recording evidence for a submission.

## Studionet demo

The demo was deployed with a separate test account to Studionet (chain ID 61999) at `0x9E3b04a9A0cB735EE6AC4E98Cc87386a993B8dC6`. The two calls below were finalized successfully and returned the expected labels when read with `get_review`.

- [FOMC statement review](https://explorer-studio.genlayer.com/tx/0x10f67eddf5e6f159774db037b69f7da07899bfcc7263af0bf22db7db2c590c03) returned `fomc_rate_decision`.
- [Official remarks review](https://explorer-studio.genlayer.com/tx/0x333c24e3375842bb63beb00cec87ae67e6a083fcc479bec1d834b08dfb11f16a) returned `official_remarks`.

Studionet is temporary. Use the instructions above to reproduce the demo if the data has been reset.

## Local tests

Run this command from the repository root with Python 3.12 or later.

```sh
python -m unittest discover -s tests -v
```

The suite exercises the contract with simulated GenLayer calls, web responses, and model responses. It checks storage, evidence matching, validator disagreement, and URL restrictions. A deployment and real-network calls are separate from this suite.
