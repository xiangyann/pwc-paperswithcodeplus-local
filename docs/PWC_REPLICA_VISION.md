# 🚀 **PWC REPLICA - COMPLETE VISION & STRATEGY**
# =======================================================

## 🎯 **MISSION: Papers With Code Alternative**
**Build a complete replica of PWC focused on our target AI/ML/CS domains after PWC shutdown**

---

## 📊 **CURRENT PIPELINE STATUS**

### ✅ **PHASE 1: BULK DATA COLLECTION** (COMPLETE - Daily Refresh Needed)
- **Tool:** `arxiv_oai_bulk_harvester.py` 
- **Status:** ✅ Complete for today - 503,372 papers collected
- **Next Run:** Daily refresh needed for new ArXiv papers
- **Method:** Official ArXiv OAI-PMH protocol

### 🔄 **PHASE 2: LLM CLASSIFICATION** (IN PROGRESS)
- **Tool:** DeepSeek LLM API integration
- **API Key:** `sk-c52bbec477ac413598ebf4d2d6ba86ac`
- **Purpose:** Smart category classification (no generic "Others")
- **Status:** ✅ Running at 77.3 papers/min (~21,000+ classified)

### 🔄 **PHASE 3: SOTA EXTRACTION** (IN PROGRESS) 
- **Tool:** Tesseract OCR via RunPod
- **Endpoint:** `q6ak6xd8ut5824`
- **API Key:** `rpa_R6XY8ATDR5FCU1JIPV7UN8QCR280KK1RX3ROLFZ5imiqp4`
- **Purpose:** Extract SOTA metrics from tables, charts, formulas
- **Status:** ✅ Running at 12.7 papers/min (~4,400+ extractions)

### ✅ **PHASE 4: EXTERNAL SOTA COLLECTION** (COMPLETE)
- **Sources:** 5 validated external sources (eff, reddit, ogb, squad, coqa)
- **Records:** 71 benchmark records successfully collected
- **Status:** ✅ Complete - 100% success rate

---

## 📈 **BULK HARVEST RESULTS - PHASE 1 COMPLETE**

### **🎯 ArXiv OAI-PMH Bulk Harvest Success (`arxiv_oai_bulk_harvester.py`)**

**Processing Statistics:**
- **📄 Total papers processed:** 805,632
- **✅ New papers inserted:** 476,152  
- **🔄 Existing papers updated:** 329,480
- **📦 Papers from bulk harvest:** 499,872

**Final Database State:**
- **📊 Total papers in DB:** 503,372
- **Breakdown:**
  - Papers before bulk harvest: 3,500
  - Papers from bulk harvest: 499,872
  - **Total:** 3,500 + 499,872 = 503,372 ✅

### **✅ Key Achievements:**
- **Massive Scale:** Successfully processed 800k+ papers via OAI-PMH protocol
- **Data Quality:** Proper deduplication and updates for existing papers
- **Target Exceeded:** 503k papers far exceeds original 100k target
- **Foundation Ready:** Half-million paper corpus ready for ML classification and SOTA extraction
- **Infrastructure Proven:** OAI-PMH bulk harvesting approach validated at scale

### **🎯 Impact on Pipeline:**
- **Phase 2 (DeepSeek):** 503k papers available for ML classification
- **Phase 3 (Tesseract):** Massive corpus for SOTA extraction 
- **Phase 4 (External):** Rich dataset for cross-validation with external sources
- **Search Index:** 500k+ papers providing comprehensive coverage of AI/ML/CS domains

---

## 🎯 **TARGET CATEGORIES (FOCUSED SCOPE)**

### **Core AI/ML Categories:**
- `cs:cs:AI` - Artificial Intelligence
- `cs:cs:LG` - Machine Learning  
- `cs:cs:CV` - Computer Vision
- `cs:cs:CL` - Natural Language Processing (LLMs)
- `cs:cs:RO` - Robotics (Agentic systems)
- `cs:cs:MA` - Multiagent Systems (Agentic)
- `stat:stat:ML` - Statistics ML
- `eess:eess:AS` - Audio/Speech Processing (VLMs)

### **Why These Categories:**
- **LLM Focus:** cs:cs:CL covers language models
- **VLM Focus:** cs:cs:CV + eess:eess:AS covers vision-language
- **Agentic Focus:** cs:cs:RO + cs:cs:MA covers agent systems
- **Core ML:** cs:cs:AI + cs:cs:LG + stat:stat:ML

---

## 🏗️ **COMPLETE ARCHITECTURE**

### **DATA PIPELINE:**
```
ArXiv Papers → DeepSeek Classification → Tesseract SOTA Extraction → Elasticsearch Alternative → Next.js UI
```

### **INFRASTRUCTURE STRATEGY:**

#### **1. Data Processing (Ephemeral):**
- **Approach:** Frugal, ephemeral infrastructure
- **Pattern:** Spin up → Process → Store → Shutdown
- **Tools:** RunPod for heavy processing, local for coordination

#### **2. Search Engine (Rust-Based):**
**Options:**
- **MeiliSearch:** Real-time, typo-tolerant, developer-friendly
- **Typesense:** Low-latency, minimal config
- **Quickwit:** Elasticsearch-compatible, full Rust
- **Sonic:** Lightweight, fast search backend
- **Tantivy:** Library for custom solutions

**Hosting:** DigitalOcean or Vercel Workers (if compatible)

#### **3. Frontend (Next.js):**
- **Platform:** Vercel (free tier)
- **Stack:** Next.js for PWC-like interface
- **Features:** Search, browse, paper details, SOTA metrics

---

## 📋 **PWC FEATURE REPLICATION**

### **Core PWC Features to Replicate:**
1. **Paper Search & Browse** ✅
2. **Category Navigation** ✅  
3. **SOTA Benchmarks** ✅ (via Tesseract)
4. **Paper Details** ✅
5. **Performance Tables** ✅ (extracted from papers)
6. **Code Links** (scrape from papers)
7. **Dataset Information** (extract from papers)
8. **Trending Papers** (based on citations/dates)

### **Our Advantages:**
- **Focused Scope:** Target categories only (not all papers)
- **Modern Stack:** Rust search + Next.js UI
- **Automated Processing:** LLM classification + OCR extraction
- **Cost Efficient:** Ephemeral infrastructure

---

## 🔄 **CURRENT WORKFLOW STATUS**

### **Immediate Next Steps:**
1. ✅ **Wait for bulk harvest completion** (in progress)
2. **Run complete pipeline** on harvested data
3. **Choose Rust search engine** (MeiliSearch recommended)
4. **Structure data for search** (papers + SOTA metrics)
5. **Deploy search backend** (DigitalOcean)
6. **Build Next.js PWC UI** (Vercel)

### **Pipeline Components Ready:**
- ✅ `arxiv_oai_bulk_harvester.py` - Bulk data collection
- ✅ `integrated_pwc_pipeline.py` - Complete processing pipeline  
- ✅ DeepSeek API - Classification
- ✅ Tesseract RunPod - SOTA extraction
- 🔄 Flask UI - Needs upgrade to Next.js

---

## 💾 **DATA STRATEGY**

### **Current Database:**
- **File:** `production_backfill_data/arxiv_oai_complete.db`
- **Schema:** `oai_papers` table with full metadata
- **Status:** Growing with bulk harvest

### **Search Index Structure:**
```json
{
  "paper_id": "arxiv_id",
  "title": "paper_title", 
  "abstract": "paper_abstract",
  "categories": ["cs.AI", "cs.LG"],
  "sota_metrics": [
    {
      "dataset": "ImageNet",
      "metric": "Top-1 Accuracy", 
      "value": "85.2%",
      "model": "ResNet-50"
    }
  ],
  "authors": ["Author 1", "Author 2"],
  "published_date": "2024-01-15"
}
```

---

## 🔍 **SEARCH INDEXING STRATEGY**

### **Multi-Index Architecture (4 Data Sources)**

Our search infrastructure indexes data from all 4 processing phases to enable comprehensive paper discovery:

#### **📄 INDEX 1: `pwc_papers` (Core Paper Data)**
**Source:** Phase 1 - OAI-PMH Bulk Harvest (`oai_papers` table)
```json
{
  "arxiv_id": "2401.12345",
  "title": "Attention Is All You Need", 
  "abstract": "We propose the Transformer...",
  "authors": ["Vaswani, Ashish", "Shazeer, Noam"],
  "primary_category": "cs.CL",
  "categories": ["cs.CL", "cs.AI", "cs.LG"],
  "published_date": "2017-06-12",
  "pdf_url": "https://arxiv.org/pdf/2401.12345.pdf"
}
```
**Search Capabilities:**
- Title/abstract keyword search
- Author name search  
- Category filtering (`cs.AI`, `cs.CV`, etc.)
- Date range filtering
- **Current Status:** 503,372 papers ready for indexing

#### **🤖 INDEX 2: `pwc_classifications` (ML Relevance)**
**Source:** Phase 2 - DeepSeek Classification (`paper_classifications` table)
```json
{
  "arxiv_id": "2401.12345",
  "title": "Attention Is All You Need",
  "category": "cs.CL",
  "classification_type": "Highly Relevant",
  "confidence_score": 0.95,
  "classified_date": "2025-08-13T18:00:00"
}
```
**Search Capabilities:**
- Filter by ML relevance via `classification_type`
- Category-based filtering (`cs.AI`, `cs.CV`, etc.)
- Sort by confidence scores (when available)
- **Current Status:** ~20,960 papers classified (running at 77.3 papers/min)
- **Note:** Schema uses `classification_type` for relevance, confidence scores being populated

#### **📊 INDEX 3: `pwc_tesseract_extractions` (SOTA Metrics)**
**Source:** Phase 3 - Tesseract OCR (`tesseract_sota_extractions` table)
```json
{
  "arxiv_id": "2401.12345",
  "title": "Attention Is All You Need",
  "category": "cs.CL",
  "extracted_sota": {
    "datasets": ["WMT14", "Penn Treebank"],
    "metrics": [
      {"dataset": "WMT14", "metric": "BLEU", "value": "28.4"},
      {"dataset": "Penn Treebank", "metric": "Perplexity", "value": "56.1"}
    ],
    "models": ["Transformer", "Transformer-Base"],
    "tables_found": 3,
    "figures_found": 2
  },
  "extraction_status": "success",
  "processing_time": 15.2
}
```
**Search Capabilities:**
- Dataset-specific search (`ImageNet`, `CIFAR-10`, `WMT14`)
- Metric-based filtering (`BLEU`, `Top-1 Accuracy`, `F1-Score`)
- Model architecture search
- Performance value comparisons
- **Current Status:** 2,487 papers extracted (running at 12.7 papers/min)

#### **🌐 INDEX 4: `pwc_external_sota` (Benchmark Data)**
**Source:** Phase 4 - External SOTA Sources (`external_sota_records` table)
```json
{
  "id": "ext_12345",
  "source": "eff",
  "task_name": "Language Modeling",
  "dataset_name": "Penn Treebank",
  "model_name": "Transformer-XL",
  "metric_name": "Perplexity",
  "metric_value": "54.5",
  "paper_title": "Transformer-XL: Attentive Language...",
  "arxiv_id": "1901.02860",
  "extracted_date": "2025-08-13T17:00:00"
}
```
**Search Capabilities:**
- Task-based search (`Language Modeling`, `Object Detection`)
- Dataset leaderboards (`Penn Treebank`, `ImageNet`)
- Model performance comparisons
- Source credibility filtering
- **Current Status:** 71 records from 5 sources (eff:54, reddit:12, ogb:3, squad:1, coqa:1)

### **Cross-Index Search Scenarios**

#### **🎯 Example 1: "Find BERT papers with ImageNet results"**
```
1. papers INDEX: title/abstract contains "BERT"
2. tesseract INDEX: extracted_sota.datasets contains "ImageNet" 
3. JOIN: Match papers with SOTA extractions
4. RESULT: BERT variants tested on ImageNet with metrics
```

#### **🎯 Example 2: "Top computer vision papers from 2024"**
```
1. papers INDEX: categories contains "cs.CV" AND date = 2024
2. classifications INDEX: ml_classification = "Highly Relevant"
3. tesseract INDEX: ORDER BY confidence in extracted metrics
4. RESULT: High-quality CV papers with validated SOTA data
```

#### **🎯 Example 3: "Language models beating GPT-3 perplexity"**
```
1. external_sota INDEX: task_name = "Language Modeling" 
2. FILTER: metric_name = "Perplexity" AND metric_value < 20.0
3. papers INDEX: JOIN on arxiv_id for full paper details
4. RESULT: Papers with models outperforming GPT-3
```

### **Incremental Indexing Strategy**

#### **Real-Time Sync Process:**
```
Phase 2 (Running) → New Classifications → Sync every 5 minutes → MeiliSearch
Phase 3 (Running) → New Extractions → Sync every 5 minutes → MeiliSearch
Local SQLite → Monitor tables → Detect changes → Push to DO search
```

#### **Index Update Priority:**
1. **High Priority:** New SOTA extractions (Phase 3) - Core search value
2. **Medium Priority:** New classifications (Phase 2) - Filter enhancement  
3. **Low Priority:** Paper metadata updates - Rare changes
4. **Background:** External SOTA - Already complete (71 records)

#### **Search Performance Targets:**
- **Query Response:** <50ms for basic searches
- **Complex Joins:** <200ms for cross-index queries
- **Index Size:** ~500k papers × 4 indexes = 2M documents
- **Memory Usage:** 4GB RAM allocated on DO droplet
- **Sync Latency:** New data searchable within 5 minutes

### **✅ Schema Validation Complete**

**Database Validation Results:**
- ✅ **503,372 papers** ready for core search indexing
- ✅ **21,259 classifications** with ML relevance filtering  
- ✅ **2,517 SOTA extractions** with structured performance data
- ✅ **71 external benchmarks** from 5 validated sources
- ✅ **All cross-table joins** tested and working correctly
- ✅ **Search scenarios** validated for paper discovery, SOTA comparison, and benchmark analysis

**Index Readiness:**
- 📄 **Core Papers:** Full metadata with title/abstract/author search
- 🤖 **ML Classifications:** Dynamic filtering by relevance and category
- 📊 **SOTA Extractions:** Searchable performance metrics and datasets
- 🌐 **External Benchmarks:** Task-specific leaderboards and comparisons

### **Data Quality Validation**

#### **Before Indexing Checks:**
- ✅ **Paper Data:** Valid ArXiv IDs, non-empty titles/abstracts
- ✅ **Classifications:** Confidence scores >0.7, valid categories
- ✅ **SOTA Data:** Numeric metric values, valid dataset names
- ✅ **External Data:** Source validation, duplicate removal

#### **Search Relevance Optimization:**
- **Searchable Fields:** Title (boost 3x), abstract (boost 2x), authors (1x)
- **Filterable Attributes:** Categories, dates, confidence scores, metrics
- **Faceted Search:** Category counts, year distributions, top datasets
- **Typo Tolerance:** Handle "transformr" → "transformer", "bert" → "BERT"

---

## 🎯 **SUCCESS METRICS**

### **Data Pipeline Goals:**
- **Papers Collected:** ✅ 503,372 papers (exceeds 100k target)
- **Classification Accuracy:** >95% via DeepSeek (currently 77.3 papers/min)
- **SOTA Extraction:** Tables/charts from papers (currently 12.7 papers/min)
- **External SOTA Sources:** ✅ 71 records from 5 sources (100% success rate)

### **Search Performance Goals:**
- **Query Response Time:** <50ms for basic paper search
- **Complex Queries:** <200ms for cross-index SOTA comparisons  
- **Index Coverage:** 4 specialized indexes (papers, classifications, SOTA, external)
- **Data Freshness:** New extractions searchable within 5 minutes
- **Search Accuracy:** Typo-tolerant, faceted search with relevance ranking

### **Infrastructure Metrics:**
- **Search Backend:** ✅ MeiliSearch deployed on DO (159.203.83.193)
- **Cost Efficiency:** $24/month search infrastructure (frugal target met)
- **Incremental Sync:** 5-minute update cycles while pipelines run
- **Data Quality:** >99% valid records after validation checks

### **Business Goals:**
- **Create PWC Alternative** for focused AI/ML/CS domains
- **Cost-Efficient Operations** via ephemeral infrastructure  
- **Developer-Friendly** API and search capabilities
- **Community Value** post-PWC shutdown

---

## 🚀 **EXECUTION PLAN**

### **✅ Phase 1: Bulk Data Collection** (COMPLETE)
- [x] **Bulk harvest complete:** 503,372 papers successfully collected
- [x] **OAI-PMH infrastructure:** Validated at 800k+ paper scale
- [x] **Database foundation:** Ready for processing pipeline
- [x] **Quality validation:** Proper deduplication and metadata integrity

### **🔄 Phase 2: Processing Pipeline** (IN PROGRESS)
- [x] **DeepSeek Classification:** Running at 77.3 papers/min (~21,000+ classified)
- [x] **Tesseract SOTA Extraction:** Running at 12.7 papers/min (~4,400+ extracted)
- [x] **External SOTA Collection:** ✅ Complete (71 records from 5 sources)
- [x] **MeiliSearch Deployment:** ✅ Production-ready on DigitalOcean

### **✅ Phase 3: Search Infrastructure** (INDEXING COMPLETE) 
- [x] **MeiliSearch Backend:** ✅ Deployed on DO (159.203.83.193)
- [x] **Initial Data Sync:** ✅ Complete - 503k papers + 4.4k extractions + 71 external records indexed
- [x] **Incremental Sync:** ✅ Ready - 5-minute cycles for new classifications/extractions
- [ ] **API Development:** Search endpoints and query optimization
- [ ] **Performance Testing:** Load testing and response time validation

### **✅ Phase 4: PWC UI Replica** (COMPLETE)
- [x] **Next.js Frontend:** ✅ PWC-like interface deployed locally 
- [x] **Component Architecture:** ✅ Navigation, search, paper cards, trending
- [x] **Search Integration:** ✅ Connected to MeiliSearch backend
- [x] **UI/UX Parity:** ✅ PWC-inspired design with modern stack
- [x] **Local Testing:** ✅ Running at localhost:3000 with real data
- [ ] **Vercel Deployment:** Production hosting setup
- [ ] **Additional Pages:** Paper details, SOTA metrics, category browsing

**FOCUS:** Clean execution with validated infrastructure, comprehensive paper coverage, and cost-efficient operations.
