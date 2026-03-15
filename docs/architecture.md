# Phase 1 Architecture Overview

## System Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         FastAPI Application                      │
│                                                                  │
│  POST /upload          GET /jobs/{id}      GET /jobs/{id}/audit │
│       │                      │                       │           │
└───────┼──────────────────────┼───────────────────────┼───────────┘
        │                      │                       │
        ▼                      ▼                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Ingestion Orchestrator                        │
│                     (LangGraph State Machine)                    │
│                                                                  │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐    │
│  │ Detection│──▶│Extraction│──▶│Validation│──▶│Transform │    │
│  │  Agent   │   │  Agent   │   │  Agent   │   │  Agent   │    │
│  └──────────┘   └──────────┘   └──────────┘   └──────────┘    │
│       │              │              │              │            │
│       └──────────────┴──────────────┴──────────────┘            │
│                           │                                     │
│                           ▼                                     │
│                    ┌──────────────┐                            │
│                    │ Save Output  │                            │
│                    └──────────────┘                            │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Audit Repository                            │
│                   (PostgreSQL / SQLite)                          │
│                                                                  │
│  ┌─────────────────┐              ┌─────────────────┐          │
│  │ ingestion_jobs  │              │   audit_logs    │          │
│  ├─────────────────┤              ├─────────────────┤          │
│  │ job_id          │              │ id              │          │
│  │ file_name       │              │ job_id          │          │
│  │ current_status  │              │ agent           │          │
│  │ detected_format │              │ action          │          │
│  │ ...             │              │ reasoning       │          │
│  └─────────────────┘              │ entry_metadata  │          │
│                                   └─────────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

## State Flow

```
IngestionState {
  job_id: "uuid"
  file_uri: "s3://bucket/file.csv"
  detected_format: "csv" | "json" | ...
  extracted_data: [{...}, {...}]
  validation_passed: true/false
  transformed_data: [{...}, {...}]
  output_uri: "s3://output/result.json"
  audit_log: [
    {agent: "DetectionAgent", action: "...", reasoning: "..."},
    {agent: "ExtractionAgent", action: "...", reasoning: "..."},
    ...
  ]
}
```

## Agent Nodes (Phase 1 - Placeholders)

Each agent node:
1. Receives the current `IngestionState`
2. Logs its action to the audit trail
3. Updates the state
4. Returns the modified state

### Current Nodes:
- **detect_format**: Identifies file format (placeholder)
- **extract_data**: Parses file content (placeholder)
- **validate_data**: Checks schema & PII (placeholder)
- **transform_data**: Applies transformations (placeholder)
- **save_output**: Writes to destination (placeholder)

## Audit Trail Example

For a single ingestion job:

```json
[
  {
    "timestamp": "2026-02-16T15:00:00Z",
    "agent": "DetectionAgent",
    "action": "format_detection_started",
    "reasoning": "Phase 1: Placeholder detection - will implement tiered detection in Phase 2",
    "metadata": {}
  },
  {
    "timestamp": "2026-02-16T15:00:01Z",
    "agent": "ExtractorAgent",
    "action": "extraction_placeholder",
    "reasoning": "Phase 1: Extraction not yet implemented",
    "metadata": {}
  },
  {
    "timestamp": "2026-02-16T15:00:02Z",
    "agent": "ValidationAgent",
    "action": "validation_placeholder",
    "reasoning": "Phase 1: Validation not yet implemented",
    "metadata": {}
  },
  {
    "timestamp": "2026-02-16T15:00:03Z",
    "agent": "TransformationAgent",
    "action": "transformation_placeholder",
    "reasoning": "Phase 1: Transformation not yet implemented",
    "metadata": {}
  },
  {
    "timestamp": "2026-02-16T15:00:04Z",
    "agent": "OutputEngine",
    "action": "output_saved",
    "reasoning": "Phase 1: Output saved (placeholder)",
    "metadata": {"output_format": "json"}
  }
]
```

## Key Design Decisions

### 1. LangGraph over ADK/OpenAI SDK
- **Cyclic workflows**: Detection → Validation → Re-extraction loops
- **Checkpointing**: Resume from failures
- **Model agnosticism**: Mix Gemini Flash + Pro based on complexity

### 2. Tiered Detection (Phase 2)
- **Tier 1**: Deterministic (90-95% of files)
- **Tier 2**: LLM reasoning (5-10% ambiguous files)

### 3. Audit-First Design
- Every agent action logged
- Complete reasoning chain
- Compliance-ready from day 1

## Testing Strategy

- **Unit tests**: Each agent node in isolation
- **Integration tests**: Full workflow end-to-end
- **In-memory DB**: Fast, isolated test execution
- **Fixtures**: Shared test infrastructure

## Next Steps

Phase 2 will replace the placeholder nodes with real implementations:
1. Detection Agent with magic bytes + LLM fallback
2. Structural Extractor for CSV/JSON/Parquet
3. File Knowledge Base for format metadata
