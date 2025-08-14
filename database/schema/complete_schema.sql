CREATE TABLE oai_papers (
                identifier TEXT PRIMARY KEY,
                arxiv_id TEXT UNIQUE,
                title TEXT,
                authors TEXT,
                categories TEXT,
                primary_category TEXT,
                abstract TEXT,
                published_date TEXT,
                updated_date TEXT,
                doi TEXT,
                journal_ref TEXT,
                comments TEXT,
                harvested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
CREATE TABLE oai_harvest_progress (
                resumption_token TEXT,
                last_harvest TIMESTAMP,
                total_records INTEGER,
                completed BOOLEAN DEFAULT FALSE
            );
CREATE TABLE paper_classifications (
                    arxiv_id TEXT PRIMARY KEY,
                    title TEXT,
                    category TEXT,
                    classification_type TEXT,
                    confidence_score REAL,
                    classified_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (arxiv_id) REFERENCES oai_papers (arxiv_id)
                );
CREATE TABLE tesseract_sota_extractions (
                    arxiv_id TEXT PRIMARY KEY,
                    title TEXT,
                    category TEXT,
                    extracted_sota TEXT,
                    extraction_status TEXT,
                    extraction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    processing_time REAL,
                    FOREIGN KEY (arxiv_id) REFERENCES oai_papers (arxiv_id)
                );
CREATE TABLE sqlite_sequence(name,seq);
CREATE INDEX idx_arxiv_id ON oai_papers(arxiv_id);
CREATE INDEX idx_published_date ON oai_papers(published_date);
CREATE INDEX idx_categories ON oai_papers(categories);
CREATE TABLE external_sota_records (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        source TEXT NOT NULL,
                        task_name TEXT,
                        dataset_name TEXT,
                        model_name TEXT,
                        metric_name TEXT,
                        metric_value REAL,
                        paper_title TEXT,
                        arxiv_id TEXT,
                        extracted_date DATETIME,
                        raw_data TEXT,
                        UNIQUE(source, task_name, dataset_name, model_name, metric_name)
                    );
