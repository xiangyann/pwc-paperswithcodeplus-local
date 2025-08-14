# PWC+ Complete System

A comprehensive replica of Papers with Code focused on AI/ML/CS research papers with advanced search, classification, and SOTA extraction capabilities.

## 🎯 Project Overview

PWC+ is a complete academic paper discovery and research platform that replicates and extends the functionality of Papers with Code. The system processes academic papers through a sophisticated 4-phase pipeline to deliver enhanced search and research capabilities.

## 🏗️ System Architecture

### Phase 1: Data Collection
- **ArXiv OAI-PMH Harvesting**: Bulk collection of academic papers from ArXiv
- **Metadata Processing**: Automated extraction and normalization of paper metadata
- **Database Storage**: SQLite-based storage with optimized indexing

### Phase 2: LLM Classification  
- **SetFit Training**: Custom classification model for AI/ML/CS domain identification
- **DeepSeek Integration**: Advanced LLM-powered paper categorization
- **Balanced Dataset**: Curated training data for optimal classification accuracy

### Phase 3: SOTA Extraction
- **AxCell Integration**: State-of-the-art results extraction from papers
- **Performance Metrics**: Automated identification of reported model performance
- **Structured Data**: Normalized SOTA results in searchable format

### Phase 4: External Integration
- **MeiliSearch Indexing**: Production-ready search with 536K+ searchable records
- **Next.js Frontend**: Modern React-based user interface
- **API Integration**: RESTful APIs for search and data access

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- SQLite3
- MeiliSearch instance (or use our production deployment)

### Installation

1. **Clone the repository**
```bash
git clone git@gitlab.com:myself3384444/pwc-paperswithcodeplus.git
cd pwc-paperswithcodeplus
```

2. **Set up environment variables**
```bash
cp .env.example .env.local
# Edit .env.local with your API keys
```

3. **Install dependencies**
```bash
npm run install-deps
```

4. **Start the development server**
```bash
npm run dev
```

## 📊 Production Statistics

- **Papers Indexed**: 503,000+
- **Classifications**: 35,000+
- **SOTA Extractions**: 18,000+
- **External Benchmarks**: 71+
- **Search Index Size**: 11.04GB
- **Searchable Records**: 536,802

## 🛠️ Development

Run individual pipeline phases:

```bash
# Phase 1: Data Collection
python pipeline/phase1_harvesting/arxiv_oai_bulk_harvester.py

# Phase 2: Classification
python pipeline/phase2_classification/balanced_setfit_trainer.py

# Phase 3: SOTA Extraction  
python pipeline/phase3_extraction/daily_sota_extractor.py

# Phase 4: Search Integration
python pipeline/phase4_external/complete_pwc_integration.py
```

## 📁 Project Structure

```
PWC_PLUS_COMPLETE/
├── pipeline/                 # 4-phase processing pipeline
├── frontend/                # Next.js application  
├── search/                  # Search infrastructure
├── database/               # Database schemas
├── docs/                   # Documentation
└── deployment/            # Deployment configs
```

## 📜 License

MIT License - see [LICENSE](LICENSE) file for details.

---

**Built with ❤️ for the research community**
