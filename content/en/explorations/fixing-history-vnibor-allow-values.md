---
title: Registering VNIBOR Fixings
query: "VNIBOR is not in the allowable values for fixing history, which causes an error. Is there a way to register it directly?"
---

This answer is based on the "Fixing History" section (pages 348–351) of the ORE User Guide. Although VNIBOR is not included in the IR Index list in Table 81, it can be registered directly using **Generic Indices**.

---

Yes, it is possible. Although VNIBOR is a custom index not listed in the **Allowable Values** (Table 81), you can register it directly using the **Generic Index** format.

## Method: Using a Generic Index

Register the index in `fixings.txt` using the following naming format:

```
GENERIC-VNIBOR
```

Add entries to `fixings.txt` as shown below:

```
20250203 GENERIC-VNIBOR 0.04500
20250204 GENERIC-VNIBOR 0.04550
```

**Format Rules** (per Table 85):

| Component | Value |
|-----------|-------|
| Prefix | Must be `GENERIC` |
| Delimiter | `-` (hyphen) |
| NAME | Any arbitrary string |

## How It Works

When ORE needs a VNIBOR fixing, it looks up the value in `fixings.txt` under the name `GENERIC-VNIBOR`. Because indices with the `GENERIC-` prefix **accept any string**, you can freely register VNIBOR as well as any other custom indices.

## Complete fixings.txt Example

```
# fixings.txt
20250203 GENERIC-VNIBOR 0.04500
20250204 GENERIC-VNIBOR 0.04550
20250203 EUR-EURIBOR-3M 0.00250
20250204 EUR-EURIBOR-3M 0.00255
```

> ⚠️ **Note**: For ORE to map VNIBOR fixing values to the corresponding index curve internally, the index name referenced in `curveconfig.xml` and your market data configuration must match `GENERIC-VNIBOR`.
