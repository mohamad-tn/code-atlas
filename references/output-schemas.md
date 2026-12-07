# Code Atlas Output Schemas

## 1. `.code-atlas/graph.json`

```json
{
  "schema_version": "2.0.0",
  "updated_at": "2026-12-07T00:00:00Z",
  "stats": {
    "total_files": 420,
    "last_delta_files": 6,
    "token_savings_pct": 96
  },
  "nodes": [
    {
      "id": "orders",
      "title_ar": "خدمة الطلبات",
      "title_en": "Orders Service",
      "framework": "ABP .NET 9",
      "file": "services/orders-abp/src/OrderAppService.cs",
      "sha256": "a94f2c...",
      "coverage_pct": 82,
      "churn_count": 7,
      "has_drift": true,
      "symbols": [
        {
          "name": "CreateOrderAsync",
          "line": 142,
          "signature": "Task<OrderDto> CreateOrderAsync(CreateOrderDto input)"
        }
      ],
      "events": ["Kafka: OrderCreatedEto"],
      "pm_summary": "Creates orders, applies discounts, and publishes OrderCreatedEto.",
      "qa_notes": "Test discount calculation and async stock reservation."
    }
  ],
  "edges": [
    {
      "from": "orders",
      "to": "inventory",
      "label": "OrderCreatedEto",
      "kind": "event"
    }
  ],
  "sessions": [
    {
      "id": "s18",
      "added": [],
      "modified": [],
      "deleted": []
    }
  ]
}
```

## 2. `.code-atlas/context-slice.json`

Fed to the AI coding agent (~400-500 tokens) before editing a target file so it respects contracts, invisible events, and untested dependents without scanning the entire repo.
