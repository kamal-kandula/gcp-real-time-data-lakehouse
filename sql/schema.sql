-- Portable starter audit table; adapt to your warehouse.
CREATE TABLE pipeline_audit (run_id VARCHAR(128), started_at TIMESTAMP, status VARCHAR(32), input_count BIGINT, output_count BIGINT, rejected_count BIGINT);
