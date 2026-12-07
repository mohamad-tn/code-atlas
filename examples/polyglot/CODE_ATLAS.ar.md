# أطلس الكود

> أُنشئ بواسطة code-atlas 1.1.0 في 2026-12-07T15:18:10Z. الحقائق حتمية، والملخصات يكتبها الوكيل.

## نظرة عامة

- ملفات الكود: 18
- روابط الاعتماد: 12

## السياقات والاعتماد بينها

```mermaid
graph LR
  c0["admin"]
  c1["api"]
  c2["proto"]
  c3["py"]
  c4["svc"]
  c5["web"]
```

## النقاط الساخنة (أكثر الملفات اعتماداً عليها)

- `api/Orders/Contracts.cs` — 2 معتمدون
- `web/lib/bus.js` — 2 معتمدون
- `web/lib/cart.ts` — 2 معتمدون
- `api/Inventory/StockHandler.cs` — 1 معتمدون
- `proto/common.proto` — 1 معتمدون
- `py/pkg/pricing.py` — 1 معتمدون
- `py/pkg/util.py` — 1 معتمدون
- `svc/inventory/store.go` — 1 معتمدون
- `web/lib/format.ts` — 1 معتمدون

## روابط الأحداث

- `api/Orders/OrderAppService.cs` → `api/Inventory/StockHandler.cs` (OrderCreatedEto)
- `web/lib/pay.js` → `web/lib/bus.js` (order.paid)

## انحراف المعمارية

- `admin/src/app/stock.component.ts`: component-uses-httpclient: move HTTP calls to a service or store
- `api/Orders/OrderAppService.cs`: layer-bypass: AppService/Controller depends on DbContext directly; use a repository or domain service
- `web/app/checkout/page.tsx`: client-imports-server-only: @prisma/client

## آخر مجموعة تغييرات (2026-12-07T15:18:10Z)

- مضاف: `admin/src/app/stock.component.ts`, `api/Inventory/StockHandler.cs`, `api/Orders/Contracts.cs`, `api/Orders/OrderAppService.cs`, `proto/common.proto`, `proto/orders.proto`, `py/pkg/__init__.py`, `py/pkg/pricing.py`, `py/pkg/util.py`, `py/tests/test_pricing.py`, `svc/cmd/main.go`, `svc/inventory/store.go`, `web/app/checkout/page.tsx`, `web/lib/bus.js`, `web/lib/cart.ts`, `web/lib/format.ts`, `web/lib/pay.js`, `web/tests/cart.test.ts`
