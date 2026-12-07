# Code Atlas — Living Architecture Report

> Generated automatically via incremental delta scan (`{{TOKEN_SAVINGS}}%` token savings).

## 1. Session Delta Summary

- **Added:** {{ADDED_COUNT}} files
- **Modified:** {{MODIFIED_COUNT}} files
- **Deleted:** {{DELETED_COUNT}} files

## 2. Bounded Contexts & Cross-Service Flow

```mermaid
graph LR
  %% Populated from .code-atlas/graph.json
  Client[Client / UI] --> API[Application Services]
  API -.->|EventBus / Kafka| Worker[Async Handlers]
```

## 3. Feature-to-Code & Impact Matrix

| Feature / Context | Primary File | Framework | Coverage | Impacted Dependents |
| :--- | :--- | :--- | :--- | :--- |
| {{FEATURE_NAME}} | `{{FILE_PATH}}` | {{FRAMEWORK}} | {{COVERAGE}} | {{DEPENDENTS}} |

## 4. Architectural Drift & QA Checklist

- [ ] Verify all `0%` coverage impacted paths listed in `.code-atlas/graph.json`.
- [ ] Resolve any boundary violations flagged by the Drift Radar.
