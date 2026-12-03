# Milestone 4 — Maritime AI Copilot / FreightQuote AI

## 1. Deployment and execution

Source: Maritime_AI_Copilot_Docker_Routing_Fix.zip. Run commands from the extracted maritime_docker folder in Windows PowerShell with Docker Desktop running. Freight is the supported application.

```powershell
Copy-Item .env.example .env
```

Set APP_KIND=Freight in .env. Keep tokens and JWT secrets private. For each mode, edit AI_MODE in .env, then run the corresponding command below. Do not overwrite an existing .env.

| Mode | AI_MODE | Command | Behaviour |
|---|---|---|---|
| OFF | off | `docker compose up -d --build --force-recreate` | Taught answers, SQL, BM25; neural models disabled |
| LITE CPU | lite | `docker compose up -d --build --force-recreate` | Smaller Qwen in FP32 |
| LITE GPU | lite | `docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build --force-recreate` | 4-bit quantisation |
| FULL GPU | full | `docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build --force-recreate` | Qwen 3B FP16, NLLB and retrieval models |
| AUTO CPU | auto | `docker compose up -d --build --force-recreate` | LITE at 16 GiB RAM or more, otherwise OFF |
| AUTO GPU | auto | `docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build --force-recreate` | FULL at 12 GiB VRAM or more; LITE at 4 GiB or more or sufficient RAM; otherwise OFF |

GPU requires NVIDIA drivers and Docker GPU support. Open http://localhost:8000 and inspect Admin > System Check and GPU & models. Check actual loaded mode, not just requested mode.

```powershell
docker compose ps
docker compose logs -f app
docker stats
docker compose exec app python -m pip freeze
```

## 2. Measured optimization experiments

The CPU and GPU optimization notebooks contain the following recorded results. These are standalone model experiments, not Docker Copilot end-to-end benchmarks. The CPU prompt is a three-line poem about AI. GPU models were loaded sequentially; memory values must not be added as if measured concurrently.

| Experiment | Model load time (s) | Measured memory | Inference time (s) |
|---|---:|---|---:|
| CPU Torch FP32 | Not recorded | Not recorded | 22.19 |
| CPU OpenVINO INT8 | Not recorded | Not recorded | 18.34 |
| CPU GGUF Q4 (llama.cpp) | Not recorded | Not recorded | 5.81 |
| GPU Gemma 2B 8-bit | Not recorded | 2.83 GB allocated; 2.96 GB peak | Not recorded |
| GPU Flan-T5 XL 8-bit | Not recorded | 4.20 GB allocated; 4.44 GB peak | Not recorded |
| GPU Gemma 2B BF16 | Not recorded | 4.68 GB allocated; 4.68 GB peak at reported checkpoint | Not recorded |

GGUF was 3.82x faster than the CPU baseline (73.8% less inference time); OpenVINO was 1.21x faster (17.4% less time). GGUF and OpenVINO remain notebook experiments, not integrated Docker backends. GPU experiments used Gemma and Flan-T5 rather than the deployed Qwen/NLLB stack.

### Docker benchmark (pending execution)

| Mode | Model load seconds | Peak container RAM | Peak GPU VRAM | Mean seconds per answer | Correct / 10 |
|---|---|---|---|---|---|
| OFF | N/A (neural models off) | Pending | N/A | Pending | Pending |
| LITE CPU | Pending | Pending | N/A | Pending | Pending |
| LITE GPU | Pending | Pending | Pending | Pending | Pending |
| FULL GPU | Pending | Pending | Pending | Pending | Pending |
| AUTO | Record selected mode | Pending | Pending if GPU | Pending | Pending |

Use benchmark.csv supplied with the project: repeat the same ten questions in each mode, add CPU/GPU variants and AUTO as needed. Record hardware, effective mode, cold/warm cache, time from model load start to completion (or explicitly mark startup time if measuring health readiness), peak RAM from docker stats and GPU memory from nvidia-smi, and elapsed time from submission to complete answer. Grade correctness against the expected answer and database snapshot, not merely HTTP success. Use a new chat for each test; distinguish cache hits from fresh answers. Include failed requests in the denominator and report timeouts separately.

## 3. Taught-question coverage and answer rate

The supplied taught_seed.csv contains exactly 200 unique starter questions, not more than 200. Additional user-taught questions may exist in a running database but are not verified here. Topic grouping below is editorial, based on the actual question text.

| Topic | Count |
|---|---:|
| Incoterms | 16 |
| Customs and trade compliance | 17 |
| Shipping documents | 14 |
| Containers and cargo | 18 |
| Freight pricing and surcharges | 17 |
| Port operations and routes | 31 |
| Insurance and trade finance | 9 |
| Quote workflow and industry roles | 10 |
| Account and Copilot basics | 12 |
| Agents and simulators | 14 |
| Data ingestion and Copilot tools | 15 |
| Administration and governance | 12 |
| Risk and performance metrics | 8 |
| Maritime law and chartering | 7 |
| **Total** | **200** |

| Metric | Before | After |
|---|---|---|
| Starter import coverage | 2/200 (1%, user-reported) | 200/200 (100%, isolated SQLite repair test reported earlier; deployed count not verified) |
| Correct answer rate | Not measured | Not measured |

Import coverage is not answer accuracy. To establish before/after answer rate, run the same 200 questions plus live SQL questions on the original and repaired builds using equivalent database snapshots. Correct answer rate = correct answers / total questions × 100. Record expected and actual answers, mode, answer layer and pass/fail. The reported generic briefing for Suez and quote approval questions demonstrates routing failures, not a measured overall accuracy rate.

## 4. Tuning, problems and fixes

| Problem | Change | Limitation / validation |
|---|---|---|
| Only 2/200 taught questions appeared | Transactional bootstrap inserts missing starter answers independently of RAG/model loading; preserves edits | SQLite repair test reported passed; verify deployed count |
| Different questions returned the same agent briefing | Dedicated read-only freight handlers before generic routing | Fixture tests reported passed; browser validation pending |
| Suez congestion returned unrelated agents | Query monitored ports near the passage | 1,800 km proximity proxy, not a complete itinerary |
| Quote approval returned generic briefing | Filter Pending Approval status | Verify against current quote records |
| High model memory | Hardware-based modes, GPU 4-bit LITE, smaller CPU model and fallback | Actual Docker memory and latency pending; OS OOM not guaranteed recoverable |
| Drive mount missing | Local rag_input mount and knowledge-base reload | Actual RAG builder output required; not supplied |
| Database backup warning | Persistent app_data volume and /data/backup | Not automatic cloud backup; export separately |
| Repeated downloads | Persistent hf_cache volume | First download still required |

Use `docker compose cp app:/data/backup ./backup-export` to export backups. Copy RAG builder output into rag_input and reload from AI Copilot > Knowledge base. `docker compose down` retains named volumes; do not use `down --volumes` unless intentionally deleting data.

## 5. Complete taught-question catalogue

Numbers refer to original CSV row order (excluding header). Answers and keywords remain in taught_seed.csv.

### Incoterms

- Q001: What is the difference between FOB and CIF?
- Q002: What does EXW mean in Incoterms?
- Q003: What does DDP mean in Incoterms?
- Q004: What does CFR mean in Incoterms?
- Q005: What is the difference between FCA and FOB?
- Q006: Which Incoterms are only for sea freight?
- Q007: What changed in Incoterms 2020?
- Q008: What does DAP mean in Incoterms?
- Q078: What does FAS mean in Incoterms?
- Q079: What does CPT mean in Incoterms?
- Q080: What does CIP mean in Incoterms?
- Q081: What does DPU mean in Incoterms?
- Q082: Which Incoterm gives the buyer the most responsibility?
- Q083: Which Incoterm gives the seller the most responsibility?
- Q084: Who pays for export clearance under FOB?
- Q085: Who pays for import clearance under CIF?

### Customs and trade compliance

- Q009: What is an HS code?
- Q010: How many digits does an HS code have?
- Q011: How does the customs agent use the HS code chapter?
- Q012: What is a customs hold?
- Q013: How is import duty calculated?
- Q014: What is a Bill of Entry?
- Q015: What is an AEO?
- Q016: What is a certificate of origin?
- Q094: What is a phytosanitary certificate?
- Q095: What is a fumigation certificate?
- Q096: What is a BIS certificate in Indian imports?
- Q097: What is an IMDG declaration?
- Q098: What is a drug control certificate?
- Q099: What is an IGST in Indian customs?
- Q100: What is the difference between a bonded warehouse and a regular warehouse?
- Q101: What is customs brokerage?
- Q102: What is a red channel vs green channel in customs?

### Shipping documents

- Q017: What is a Bill of Lading?
- Q018: What is the difference between a master B/L and a house B/L?
- Q019: What is a packing list?
- Q020: What is a commercial invoice?
- Q021: What is a sea waybill?
- Q022: What is a telex release?
- Q086: What is a Shipping Bill?
- Q087: What is a Delivery Order in shipping?
- Q088: What is an Arrival Notice?
- Q089: What is a Mate's Receipt?
- Q090: What is a clean Bill of Lading?
- Q091: What is a claused or dirty Bill of Lading?
- Q092: What is a switch Bill of Lading?
- Q093: What is an Air Waybill?

### Containers and cargo

- Q023: What are the standard container sizes?
- Q024: What is a TEU?
- Q025: What is the difference between FCL and LCL?
- Q026: What is a reefer container?
- Q027: What is breakbulk cargo?
- Q028: What are dangerous goods in shipping?
- Q103: What is a 40 ft High Cube container?
- Q104: What is an open-top container?
- Q105: What is a flat-rack container?
- Q106: What is out-of-gauge (OOG) cargo?
- Q107: What is a tank container (ISO tank)?
- Q108: What is VGM in ocean shipping?
- Q109: What is tare weight?
- Q110: What is payload in container shipping?
- Q111: What is a container seal?
- Q112: What is stuffing and destuffing?
- Q113: What is RoRo shipping?
- Q114: What is bulk cargo?

### Freight pricing and surcharges

- Q029: What is BAF in freight?
- Q030: What is THC?
- Q031: What is CAF in freight?
- Q032: What is a GRI?
- Q033: What is a peak season surcharge?
- Q034: What is chargeable weight?
- Q035: What makes up an ocean freight quote?
- Q119: What is LSS (Low Sulphur Surcharge)?
- Q120: What is a War Risk Surcharge?
- Q121: What is a Congestion Surcharge?
- Q122: What is a Documentation Fee?
- Q123: What is ISPS surcharge?
- Q124: What is chassis split or chassis fee?
- Q125: What is deadfreight?
- Q126: What is a spot rate vs contract rate?
- Q127: What is FAK in ocean freight?
- Q128: How is target margin used in FreightQuote AI?

### Port operations and routes

- Q036: What is demurrage?
- Q037: What is detention?
- Q038: What is the difference between demurrage and detention?
- Q039: How can demurrage be reduced?
- Q040: What is port congestion?
- Q041: What does the congestion index mean in FreightQuote AI?
- Q042: What is transshipment?
- Q043: What is a feeder vessel?
- Q044: What happens to shipping when the Suez Canal is closed?
- Q045: How does weather affect shipping routes?
- Q046: What is a chokepoint in shipping?
- Q047: How does the monsoon affect shipping in India?
- Q115: What is a mother vessel?
- Q116: What is slow steaming?
- Q117: What is AIS in maritime tracking?
- Q118: What is MMSI?
- Q130: What is ETA vs ETD?
- Q131: What is ATA vs ATD?
- Q132: What is cut-off time (gate-in cut-off)?
- Q133: What is a blank sailing?
- Q134: What is port dwell time?
- Q135: What is turn-around time at a port?
- Q136: What is hinterland connectivity?
- Q137: What is an ICD (Inland Container Depot)?
- Q138: Why is JNPT Nhava Sheva important?
- Q139: Why is the Strait of Malacca important?
- Q140: Why is the Strait of Hormuz important?
- Q141: Why is the Panama Canal important?
- Q142: Why is the Bosphorus important?
- Q143: What happens when a port is congested in FreightQuote AI?
- Q144: What is a storm deviation in shipping?

### Insurance and trade finance

- Q048: What is marine cargo insurance?
- Q049: What are Institute Cargo Clauses A, B and C?
- Q050: What is general average?
- Q051: Does marine insurance cover war and strikes?
- Q052: What is a letter of credit?
- Q053: What is documentary collection?
- Q054: What payment terms are used in international trade?
- Q055: What is UCP 600?
- Q129: What is cargo insurance deductible?

### Quote workflow and industry roles

- Q056: When does a quote need Admin approval in FreightQuote AI?
- Q057: How is the risk score of a quote calculated?
- Q058: How is the price of a quote calculated?
- Q059: Why is my quote On Hold?
- Q060: What are the SLA times for tickets?
- Q061: What is the four-eyes rule in approvals?
- Q062: Who can approve a re-route?
- Q063: What is the difference between a freight forwarder and a carrier?
- Q064: What is an NVOCC?
- Q065: What is a free time in shipping?

### Account and Copilot basics

- Q066: How do I change my profile picture?
- Q067: What do Active and Inactive mean in the Admin user list?
- Q068: How does an Admin change a user's role?
- Q069: Can an Admin change another Admin's role?
- Q070: How do I add a new user?
- Q071: How do I deactivate or lock a user account?
- Q072: Why is my account locked?
- Q073: How do I reset my password?
- Q074: How long does a sign-in session last?
- Q075: What roles exist in this platform?
- Q076: Does the Copilot make up numbers?
- Q077: Which languages does the Copilot understand?

### Agents and simulators

- Q145: What agents run in FreightQuote AI?
- Q146: What does Route Watch agent do?
- Q147: What does Quote Watch agent do?
- Q148: What does Weather Watch agent do?
- Q149: What does Customs Watch agent do?
- Q150: What does Anomaly Watch agent do?
- Q151: What is the Digital Twin in FreightQuote AI?
- Q152: What does the Route Simulator do?
- Q153: What does the Quote Cost Simulator do?
- Q154: What does the Pricing and Margin Simulator do?
- Q155: What does the Carrier Outage Simulator do?
- Q156: What does the Storm Simulator do?
- Q157: What does the Customs Simulator do?
- Q158: What is P10 to P90 in simulators?

### Data ingestion and Copilot tools

- Q159: How do I upload live data into FreightQuote AI?
- Q160: How does AIS live push work?
- Q161: What happens to rejected rows in Data Feed Center?
- Q162: What is the Intelligence Engine?
- Q163: What does the Approvals page do?
- Q164: How can I export data as CSV or PDF?
- Q165: What is the Knowledge Base tab in AI Copilot?
- Q166: What is the Document Translator in AI Copilot?
- Q167: How do I use Voice Input in AI Copilot?
- Q168: How do I open the Command Palette?
- Q169: How do I export a Copilot table to CSV?
- Q170: How do I see the SQL query behind a Copilot answer?
- Q171: How does Copilot handle typos?
- Q172: How does Copilot handle follow-up questions?
- Q173: What happens when Copilot is in OFF or LITE mode?

### Administration and governance

- Q174: What is Copilot Insights in Admin?
- Q175: What is Teach Copilot in Admin?
- Q176: What is System Check in Admin?
- Q177: What is Data Governance in Admin?
- Q178: What is Audit Log in Admin?
- Q179: What is the Capability Matrix (RBAC)?
- Q180: What can a Freight Broker do?
- Q181: What can an Operations Manager do?
- Q182: What can an Auditor do?
- Q183: What can a Customer role see?
- Q184: How does FreightQuote AI protect sensitive data?
- Q185: What is the SLA for Critical vs Warning tickets?

### Risk and performance metrics

- Q186: How is port weather risk scored?
- Q187: How does FreightQuote AI predict port congestion?
- Q188: How does FreightQuote AI predict shipment delay risk?
- Q189: What is a customer priority tier?
- Q190: What is credit risk in FreightQuote AI?
- Q191: What is carrier average cost index?
- Q192: What is carrier on-time percentage?
- Q193: What is a quote margin percentage?

### Maritime law and chartering

- Q194: What is a charter party?
- Q195: What is laytime?
- Q196: What is despatch?
- Q197: What is force majeure in shipping?
- Q198: What is cabotage?
- Q199: What is port state control?
- Q200: What is a bonded carrier?

## 6. Evidence and outstanding work

Sources: CPU_Optimization(2).ipynb (recorded inference outputs), GPU_Optimization.ipynb (VRAM outputs), latest Docker ZIP (README, compose, entrypoint, freight_exact.py, taught_seed.csv, benchmark.csv), and user-reported Copilot failures. Docker runtime benchmarks and end-to-end answer-rate tests remain outstanding. No missing measurements have been invented.
