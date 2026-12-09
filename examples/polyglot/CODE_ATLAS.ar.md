# دليل استكشاف المستودع — أطلس الكود

> Code Atlas 1.4.1 · 2026-12-09T13:14:03Z

خريطة بنيوية تقريبية للعلاقات المكتشفة. لا تستنتج المعنى التجاري ولا تثبت غياب علاقة لم تُكتشف.

[افتح الخريطة التفاعلية](CODE_ATLAS.html)

## ابدأ من هنا

| السياق | الملفات | العلاقات العابرة للسياقات |
| --- | ---: | ---: |
| web/lib | 4 | 2 |
| py/pkg | 3 | 1 |
| api/Orders | 2 | 2 |
| proto | 2 | 0 |
| admin/src | 1 | 0 |
| api/Inventory | 1 | 2 |
| py/tests | 1 | 1 |
| svc/cmd | 1 | 1 |
| svc/inventory | 1 | 1 |
| web/app | 1 | 1 |
| web/tests | 1 | 1 |

## خريطة السياقات

```mermaid
graph LR
  c0["admin/src"]
  c1["api/Inventory"]
  c2["api/Orders"]
  c3["proto"]
  c4["py/pkg"]
  c5["py/tests"]
  c6["svc/cmd"]
  c7["svc/inventory"]
  c8["web/app"]
  c9["web/lib"]
  c10["web/tests"]
  c1 -->|1| c2
  c2 -->|1| c1
  c5 -->|1| c4
  c6 -->|1| c7
  c8 -->|1| c9
  c10 -->|1| c9
```

## ملفات محورية ورموزها

- [`api/Orders/Contracts.cs`](../../tests/fixtures/polyglot/api/Orders/Contracts.cs) — 2 اعتماد مكتشف; رموز مكتشفة: [`api/Orders/Contracts.cs`](../../tests/fixtures/polyglot/api/Orders/Contracts.cs#L2) (`OrderInput`), [`api/Orders/Contracts.cs`](../../tests/fixtures/polyglot/api/Orders/Contracts.cs#L3) (`OrderCreatedEto`), [`api/Orders/Contracts.cs`](../../tests/fixtures/polyglot/api/Orders/Contracts.cs#L4) (`ShopDbContext`)
- [`web/lib/bus.js`](../../tests/fixtures/polyglot/web/lib/bus.js) — 2 اعتماد مكتشف
- [`web/lib/cart.ts`](../../tests/fixtures/polyglot/web/lib/cart.ts) — 2 اعتماد مكتشف; رموز مكتشفة: [`web/lib/cart.ts`](../../tests/fixtures/polyglot/web/lib/cart.ts#L3) (`total`), [`web/lib/cart.ts`](../../tests/fixtures/polyglot/web/lib/cart.ts#L4) (`fmt`)
- [`api/Inventory/StockHandler.cs`](../../tests/fixtures/polyglot/api/Inventory/StockHandler.cs) — 1 اعتماد مكتشف; رموز مكتشفة: [`api/Inventory/StockHandler.cs`](../../tests/fixtures/polyglot/api/Inventory/StockHandler.cs#L2) (`StockHandler`), [`api/Inventory/StockHandler.cs`](../../tests/fixtures/polyglot/api/Inventory/StockHandler.cs#L4) (`HandleEventAsync`)
- [`proto/common.proto`](../../tests/fixtures/polyglot/proto/common.proto) — 1 اعتماد مكتشف; رموز مكتشفة: [`proto/common.proto`](../../tests/fixtures/polyglot/proto/common.proto#L2) (`Req`), [`proto/common.proto`](../../tests/fixtures/polyglot/proto/common.proto#L3) (`Res`)
- [`py/pkg/pricing.py`](../../tests/fixtures/polyglot/py/pkg/pricing.py) — 1 اعتماد مكتشف; رموز مكتشفة: [`py/pkg/pricing.py`](../../tests/fixtures/polyglot/py/pkg/pricing.py#L4) (`Pricing`), [`py/pkg/pricing.py`](../../tests/fixtures/polyglot/py/pkg/pricing.py#L5) (`price`)
- [`py/pkg/util.py`](../../tests/fixtures/polyglot/py/pkg/util.py) — 1 اعتماد مكتشف; رموز مكتشفة: [`py/pkg/util.py`](../../tests/fixtures/polyglot/py/pkg/util.py#L1) (`helper`)
- [`svc/inventory/store.go`](../../tests/fixtures/polyglot/svc/inventory/store.go) — 1 اعتماد مكتشف; رموز مكتشفة: [`svc/inventory/store.go`](../../tests/fixtures/polyglot/svc/inventory/store.go#L3) (`Store`), [`svc/inventory/store.go`](../../tests/fixtures/polyglot/svc/inventory/store.go#L5) (`Reserve`)
- [`web/lib/format.ts`](../../tests/fixtures/polyglot/web/lib/format.ts) — 1 اعتماد مكتشف; رموز مكتشفة: [`web/lib/format.ts`](../../tests/fixtures/polyglot/web/lib/format.ts#L1) (`format`)

## مسارات الأحداث

- [`api/Orders/OrderAppService.cs`](../../tests/fixtures/polyglot/api/Orders/OrderAppService.cs) → [`api/Inventory/StockHandler.cs`](../../tests/fixtures/polyglot/api/Inventory/StockHandler.cs) (`OrderCreatedEto`)
- [`web/lib/pay.js`](../../tests/fixtures/polyglot/web/lib/pay.js) → [`web/lib/bus.js`](../../tests/fixtures/polyglot/web/lib/bus.js) (`order.paid`)

## الاختبارات وحدودها

هذه ليست نسبة تغطية. التحليل ساكن وتقريبي؛ تحقق من المصدر والاختبارات الفعلية.

**ملفات لا يصل إليها مسار اعتماد من اختبار مكتشف:** [`admin/src/app/stock.component.ts`](../../tests/fixtures/polyglot/admin/src/app/stock.component.ts), [`api/Inventory/StockHandler.cs`](../../tests/fixtures/polyglot/api/Inventory/StockHandler.cs), [`api/Orders/Contracts.cs`](../../tests/fixtures/polyglot/api/Orders/Contracts.cs), [`api/Orders/OrderAppService.cs`](../../tests/fixtures/polyglot/api/Orders/OrderAppService.cs), [`proto/common.proto`](../../tests/fixtures/polyglot/proto/common.proto), [`proto/orders.proto`](../../tests/fixtures/polyglot/proto/orders.proto), [`py/pkg/__init__.py`](../../tests/fixtures/polyglot/py/pkg/__init__.py), [`svc/cmd/main.go`](../../tests/fixtures/polyglot/svc/cmd/main.go), [`svc/inventory/store.go`](../../tests/fixtures/polyglot/svc/inventory/store.go), [`web/app/checkout/page.tsx`](../../tests/fixtures/polyglot/web/app/checkout/page.tsx), [`web/lib/bus.js`](../../tests/fixtures/polyglot/web/lib/bus.js), [`web/lib/pay.js`](../../tests/fixtures/polyglot/web/lib/pay.js)

## تنبيهات تقريبية

- [`admin/src/app/stock.component.ts`](../../tests/fixtures/polyglot/admin/src/app/stock.component.ts): component-uses-httpclient: move HTTP calls to a service or store
- [`api/Orders/OrderAppService.cs`](../../tests/fixtures/polyglot/api/Orders/OrderAppService.cs): layer-bypass: AppService/Controller depends on DbContext directly; use a repository or domain service
- [`web/app/checkout/page.tsx`](../../tests/fixtures/polyglot/web/app/checkout/page.tsx): client-imports-server-only: @prisma/client

## آخر تغييرات سجلها المسح

- **أُضيف:** [`admin/src/app/stock.component.ts`](../../tests/fixtures/polyglot/admin/src/app/stock.component.ts), [`api/Inventory/StockHandler.cs`](../../tests/fixtures/polyglot/api/Inventory/StockHandler.cs), [`api/Orders/Contracts.cs`](../../tests/fixtures/polyglot/api/Orders/Contracts.cs), [`api/Orders/OrderAppService.cs`](../../tests/fixtures/polyglot/api/Orders/OrderAppService.cs), [`proto/common.proto`](../../tests/fixtures/polyglot/proto/common.proto), [`proto/orders.proto`](../../tests/fixtures/polyglot/proto/orders.proto), [`py/pkg/__init__.py`](../../tests/fixtures/polyglot/py/pkg/__init__.py), [`py/pkg/pricing.py`](../../tests/fixtures/polyglot/py/pkg/pricing.py), [`py/pkg/util.py`](../../tests/fixtures/polyglot/py/pkg/util.py), [`py/tests/test_pricing.py`](../../tests/fixtures/polyglot/py/tests/test_pricing.py), [`svc/cmd/main.go`](../../tests/fixtures/polyglot/svc/cmd/main.go), [`svc/inventory/store.go`](../../tests/fixtures/polyglot/svc/inventory/store.go), [`web/app/checkout/page.tsx`](../../tests/fixtures/polyglot/web/app/checkout/page.tsx), [`web/lib/bus.js`](../../tests/fixtures/polyglot/web/lib/bus.js), [`web/lib/cart.ts`](../../tests/fixtures/polyglot/web/lib/cart.ts), [`web/lib/format.ts`](../../tests/fixtures/polyglot/web/lib/format.ts), [`web/lib/pay.js`](../../tests/fixtures/polyglot/web/lib/pay.js), [`web/tests/cart.test.ts`](../../tests/fixtures/polyglot/web/tests/cart.test.ts)
