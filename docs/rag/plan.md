# Knowledge base plan

Status: plan. Nothing here has been carried out except where noted. Collecting the licensed source documents again is separate work and not part of this plan.

Goal: an editor or an assistant that asks a question about DASH gets the relevant text, sees what kind of source it is, and cannot mistake a proposal for a specification.

## Two knowledge bases, not one

| | Public | Local |
|---|---|---|
| Where | This repository | A folder outside every repository, set with `IOP_CORPUS_DIR` |
| Content | Sources that anyone may read and that we may quote or link | Licensed standards, drafts, member contributions |
| Text, chunks, index | Can be rebuilt by anyone from public addresses | Never leaves the machine. Same rule for extracted text, chunks, embeddings, summaries and test questions with quotes |
| Used by | Assistants, continuous integration, the MCP server | The editor who holds the licence |

An answer from the local base is marked as such, so that it is not pasted into a public document. Cloud services get neither local documents nor anything derived from them.

## Source classes

Each source has exactly one class. A search result always shows it.

| Class | Meaning | May support a "shall" in IOP? |
|---|---|---|
| `standard` | Published ISO/IEC, ETSI, 3GPP, IETF, W3C, CTA, SCTE document, with edition | Yes |
| `agreed` | Published by DASH-IF, or approved by the Working Group | Yes |
| `draft` | Adopted working draft of a standards body, for example an Internet-Draft of a working group | Only with a note that the reference is not stable |
| `evidence` | Behaviour of software: dash.js, livesim2, conformance tool, FFmpeg | No. It shows that something works, or does not |
| `research` | Papers, tutorials, measurements | No |
| `proposal` | Change requests, contributions, issues, individual Internet-Drafts | No, until agreed |

## Fields to add to `rag/sources.yaml`

`class`, `edition`, `date`, `sha256`, `access` (`public`, `licensed`, `restricted`), `licence`, `redistribution` (`yes`, `no`, `unverified`), `supersedes`, `checked` (date the address and edition were last checked). Today's `status` field mixes class and publication state; it is replaced.

A source with `access` other than `public`, or `redistribution` other than `yes`, must not have a file, extracted text or chunk in Git. A test in `build.yml` checks this.

## Topics and sources

Only public sources are listed. "In use" means the source is in `rag/sources.yaml` today.

| Topic | `standard` / `agreed` | `draft` / `proposal` | `evidence` | IOP part | Priority |
|---|---|---|---|---|---|
| IOP v5 itself | Published Parts 1, 5 to 10 (in use) | Drafts in `specs/` | – | all | 1 |
| DASH and CMAF timing and mapping | ISO/IEC 23009-1, 23000-19 (licensed, local only); DASH-IF Guidelines-TimingModel (public) | Part 2 draft | DASH schema, `tests/` | 2, 3, 4 | 1 |
| Low latency | Low-Latency Modes r8 (pre-published) | Part 4 draft | livesim2, dash.js, FFmpeg | 4 | 1 |
| Ingest | DASH-IF Ingest specification | Open issues of that project | Reference ingest receivers | 1, 4, 12 | 2 |
| JSON form of the MPD | – | DASH-IF JSON Schema for MPD, Community Review until 2027-02-28 | Converter and test vectors of `dash-json-schema` | 1, 2 | 2 |
| Content Steering, CMCD, CMSD | DASH-IF Content Steering; ETSI TS 103 998; CTA-5004, CTA-5006 | Issues #103 and #104 | dash.js | 11 | 2 |
| Conformance and tools | DASH-IF conformance software and test assets | – | Validator results per example | 12 | 2 |
| 5G Media Streaming | 3GPP TS 26.501, 26.510, 26.512 | 3GPP change requests | 5G-MAG reference tools | 1, 11 | 3 |
| DASH over MOQT | – | IETF MOQT and streaming format drafts | Public test players and relays | none yet | 3 |
| MPEG Web Tracks | – (not published) | Public MPEG output documents only | – | none yet | 3 |

Editions and document numbers in this table must be checked when the source is registered.

The last two rows are watched, not used: nothing in IOP v5 depends on them, and no text may be written into a part from them without a Working Group decision.

## How projects share knowledge

- Each project stays the only home of its own text. The knowledge base stores an address, a commit or edition and a checksum, not a copy, for everything in a public repository.
- Links between topics are kept as data: feature, requirement in a part, clause in the standard, example, test result. `rag/features/feature-inventory.yaml` is the start. The [maturity assessment](../reconciliation/maturity-parts-2-3-11-12-13.md) lists what is missing in it.
- Unpublished work of other projects is not named or described here.

## Tool changes

| Today | Change |
|---|---|
| Chunks break at 1200 characters and at lines that look like headings | Chunk by clause, with clause number and title. Tables stay whole, rows carry their column heads |
| Word search only | Keep it: identifiers such as `@availabilityTimeOffset` need exact matches. Add a local embedding model beside it only if the test questions show a gain |
| Results show a source id | Show class, edition, clause and address |
| No measurement | 50 test questions with the expected clause, 10 of which have no answer in the sources. Run on every change |
| Corpus path is fixed | `IOP_CORPUS_DIR`; without it, only public sources are used |
| DOCX and PDF only | Read Bikeshed sources and built HTML directly |

## Steps

| Step | Result | Size |
|---|---|---|
| 1 | New fields for all registered sources, and the test that guards Git | small |
| 2 | Public base from the published IOP parts, Timing Model, r8 and Ingest; clause-based chunks | medium |
| 3 | Test questions and measurement | small |
| 4 | MCP server answers with class, edition and clause | small |
| 5 | Local base with the licensed standards, after the documents have been collected again | medium, waits |
| 6 | Topics of priority 2, then 3 | medium |

Steps 1 to 4 need no licensed document.

## Open points

- **Feature list from an unpublished ISO draft.** `rag/reports/iso-23009-1-6th-edition-feature-extraction.md` and part of `rag/features/feature-inventory.yaml` list elements, attributes and clause numbers in our own words, taken from a merged draft of ISO/IEC 23009-1. They have been public since August 2026. The project owner has to decide whether they stay, wait for the published edition, or are removed.
- **Tutorial.** `rag/corpus/tutorials/DASH-Tutorial-MHV-2022.pdf` has no licence statement. `redistribution: unverified` until its author confirms the rights, also for third-party images. It must not be distributed further before that.
- **DVB assessment** in the feature inventory: the permission to reproduce it is not recorded.
