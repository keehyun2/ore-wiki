---
title: Trade Components
sources: [summaries/products.md]
brief: Reusable XML component elements used to define financial products in ORE.
---

# Trade Components

ORE trade components are reusable **XML sub-nodes** shared across multiple trade types. Combining these modular building blocks makes it straightforward to define complex derivatives.

## Overview

ORE supports over 100 trade types, each composed from fundamental building blocks. This design provides:
- **Consistency**: Reusing the same components across multiple products
- **Efficiency**: Minimizing duplicated configuration
- **Flexibility**: Composing diverse products from standard building blocks

## Component Categories

### 1. Option Components

#### OptionData (p.365-372)

Option parameters used within containers such as `SwaptionData` and `FXOptionData`.

| Element | Description |
|---------|-------------|
| **LongShort** | Position direction (`Long`/`Short`) |
| **OptionType** | Option type (`Call`/`Put`) |
| **Style** | Exercise style (`European`/`Bermudan`/`American`) |
| **Settlement** | Settlement type (`Cash`/`Physical`) |
| **SettlementMethod** | Cash settlement method |
| **NoticePeriod** | Advance notice period for Bermudan options |
| **ExerciseDates** | Eligible exercise dates |
| **Premiums** | Option premiums |
| **AutomaticExercise** | Whether automatic exercise applies |
| **PayOffAtExpiry** | Whether payoff is paid at expiry |

#### Premiums (p.372-373)

Defines option premium payments.

| Element | Description |
|---------|-------------|
| **Amount** | Premium amount |
| **Currency** | Payment currency |
| **PayDate** | Payment date |
| **Type** | Standard premium or refundable premium |

### 2. Leg Components

#### LegData (p.374-379)

Core structure for all multi-leg instruments.

| Element | Description |
|---------|-------------|
| **LegType** | Leg type (`Fixed`/`Floating`/`CMS`/`CPI`/`Equity`, etc.) |
| **Payer** | Payer flag (`true`/`false`) |
| **Currency** | Leg currency |
| **Notionals** | Notional amount (single value or schedule) |
| **DayCounter** | Day-count convention |
| **PaymentConvention** | Payment date business-day convention |
| **PaymentCalendar** | Payment date calendar |
| **PaymentLag** | Payment lag in days |
| **NotionalAmortization** | Notional amortization schedule |

#### ScheduleData (p.379-384)

Flexible configuration for generating payment-stream schedules.

**Modes**:
- **Rules**: Rule-based schedule generation
- **Dates**: Explicit list of dates
- **Derived**: Derived from another schedule

**Rules Mode Parameters**:
- **StartDate**: Start date
- **EndDate**: End date
- **Tenor**: Period tenor (e.g., `3M`, `6M`)
- **Calendar**: Business-day calendar
- **Convention**: Business-day convention (`F`/`M`/`MP`/`P`/`UN`, etc.)
- **Rule**: Date generation rule (`Forward`/`Backward`/`Zero`/`Termination`)
- **EndOfMonth**: End-of-month flag

#### FixedLegData (p.384-385)

Defines a fixed-rate leg.

| Element | Description |
|---------|-------------|
| **Rates** | Fixed coupon rate (single value or schedule) |

#### FloatingLegData (p.385-392)

Defines a floating-rate leg.

| Element | Description |
|---------|-------------|
| **Index** | Ibor/OIS/BMA/SIFMA index name |
| **FixingDays** | Number of fixing days |
| **FixingCalendar** | Fixing date calendar |
| **Spread** | Spread over index (single value or schedule) |
| **Gearings** | Gearing / leverage multiplier |
| **Caps** | Rate cap |
| **Floors** | Rate floor |

### 3. Indexing and Conversion

#### Indexings (p.394-398)

Applies FX conversion and index fixings to cash flows.

| Element | Description |
|---------|-------------|
| **Index** | Conversion or fixing index name |
| **FixingDays** | Number of fixing days |
| **FixingCalendar** | Fixing calendar |
| **IsInArrears** | Whether fixing is in arrears |

### 4. Specialized Leg Types

#### CMSLegData (p.399-401)

Defines a Constant Maturity Swap (CMS) leg.

| Element | Description |
|---------|-------------|
| **Index** | CMS index (e.g., `CMS-10Y`, `CMS-30Y`) |
| **FixingDays** | Number of fixing days |
| **FixingCalendar** | Fixing calendar |

#### CPILegData (p.413-417)

Defines an inflation-linked leg.

| Element | Description |
|---------|-------------|
| **Index** | CPI index (e.g., `EUHICPXT`, `UKRPI`) |
| **Interpolated** | Whether index values are interpolated |
| **Lag** | Observation lag (in months) |
| **Frequency** | Frequency (for zero-coupon structures) |

#### EquityLegData (p.409-413)

Defines an equity-linked leg.

| Element | Description |
|---------|-------------|
| **EquityName** | Underlying equity name |
| **InitialPrice** | Initial price for return calculation |
| **EquityCreditCurve** | Credit curve associated with the equity underlying |

### 5. Strike and Barrier Components

#### StrikeData (p.437-439)

Defines option strike prices.

| Element | Description |
|---------|-------------|
| **Strike** | Strike value (single value or schedule) |
| **StrikeType** | Strike type (`Absolute`/`Relative`/`Moneyness`/`Delta`/`Variance`) |
| **StrikeCurrency** | Strike currency (if different from payoff currency) |

#### BarrierData (p.439-441)

Defines barrier levels and types for barrier options.

| Element | Description |
|---------|-------------|
| **Level** | Barrier level (single value or schedule) |
| **Type** | Barrier type (`Down`/`Up`/`DownUp`/`DoubleBarrier`, etc.) |
| **Style** | Barrier monitoring style (`American`/`European`/`Discrete`) |
| **Rebate** | Rebate amount |

### 6. Product-Specific Components

#### BasketData (p.431-437)

Defines a multi-underlying basket.

| Element | Description |
|---------|-------------|
| **Underlying** | List of underlyings |
| **BasketConstituentData** | Detailed constituent data |

#### Underlying (p.433-437)

Defines a single underlying asset.

| Element | Description |
|---------|-------------|
| **Type** | Asset type (`Equity`/`FX`/`Commodity`, etc.) |
| **Name** | Underlying name |
| **IdentifierType** | Identifier type (`RIC`/`ISIN`/`WPI`, etc.) |
| **Weight** | Weight within a basket |
| **PriceType** | Price type (`Spot`/`Forward`/`Future`, etc.) |

## Usage Example

### Defining a Swap Leg

```xml
<LegData>
  <LegType>Floating</LegType>
  <Payer>false</Payer>
  <Currency>USD</Currency>
  <Notionals>
    <Notional>10000000</Notional>
  </Notionals>
  <DayCounter>A360</DayCounter>
  <FloatingLegData>
    <Index>USD-LIBOR-3M</Index>
    <Spread>0.0010</Spread>
  </FloatingLegData>
  <ScheduleData>
    <Rules>
      <StartDate>2024-01-01</StartDate>
      <EndDate>2034-01-01</EndDate>
      <Tenor>3M</Tenor>
      <Calendar>USD</Calendar>
      <Convention>MF</Convention>
      <Rule>Forward</Rule>
    </Rules>
  </ScheduleData>
</LegData>
```

## Composing Components

In ORE, complex instruments are assembled by combining these components:

1. **Base Trade Structure**: `Envelope` + `TradeType` + `TradeSpecificData`
2. **Multi-Leg Products**: `LegData` (`Fixed`/`Floating`/`CMS`/etc.)
3. **Option Products**: `OptionData` + `StrikeData` + (`BarrierData`)
4. **Basket Products**: `BasketData` + list of `Underlying` elements
5. **Scripted Products**: `ScriptedTradeData` (custom payoffs)

## Related Concepts

- [[summaries/products]] — Full product catalog and component details
- [[concepts/scripted-trades]] — Custom payoff scripting
- [[summaries/userguide]] — ORE XML configuration guide

## Tips for Reusing Components

1. **Modularity**: Save frequently used components as reusable templates.
2. **Consistency**: Keep parameter conventions consistent across shared components.
3. **Validation**: Validate configurations at the component level.
4. **Documentation**: Document custom component configurations clearly.
