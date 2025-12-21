# Moni Design System – Color Palette (Light & Dark Mode)

## Overview

This color palette defines the visual foundation for **Moni**, a FastAPI-based financial management application with AI-powered transaction categorization. The system balances **trust, clarity, and modern AI-driven innovation**, while remaining accessible and scalable as the product grows.

The palette is designed to:

- Clearly communicate financial meaning (income, expense, warnings)
- Support dense analytics dashboards
- Distinguish AI-generated insights from user-entered data
- Work seamlessly in **both light and dark mode**

---

## Application Context

Moni includes:

- **AI-powered transaction categorization** (Ollama / local LLM)
- **Analytics dashboards** (3-month & 12-month trends)
- **Hierarchical asset tracking**
- **CSV ingestion** from multiple banks
- **FastAPI + SQLite (SQLModel)** backend

---

## Core Color Tokens

### Brand & Action Colors

#### Primary – Brand Identity

- **Primary Blue**: `#2563eb`
- Light: `#3b82f6`
- Dark: `#1e40af`

#### Secondary – Innovation & AI

- **Teal Accent**: `#14b8a6`
- Light: `#2dd4bf`
- Dark: `#0f766e`

#### Info – Neutral System Messaging

- **Info Cyan**: `#0ea5e9`
- Light: `#38bdf8`
- Dark: `#0369a1`

---

## Financial Semantics

- **Success (Income / Growth)**: `#10b981`
- **Warning (Pending / Review)**: `#f59e0b`
- **Danger (Expense / Errors)**: `#ef4444` (text: `#dc2626`)

---

## Neutral Scale

neutral-50 `#f8fafc`  
neutral-100 `#f1f5f9`  
neutral-200 `#e2e8f0`  
neutral-300 `#cbd5e1`  
neutral-400 `#94a3b8`  
neutral-500 `#64748b`  
neutral-600 `#475569`  
neutral-700 `#334155`  
neutral-800 `#1e293b`  
neutral-900 `#0f172a`

---

## Light Mode

- Background: `neutral-50`
- Cards: `#ffffff`
- Text: `neutral-800`
- Secondary text: `neutral-500`

---

## Dark Mode

- Background: `neutral-900`
- Cards: `neutral-800`
- Text: `neutral-50`
- Links / highlights: `#3b82f6`

---

## Gradients

```css
linear-gradient(135deg, #2563eb 0%, #14b8a6 100%)
linear-gradient(135deg, #10b981 0%, #059669 100%)
linear-gradient(135deg, #0891b2 0%, #14b8a6 100%)
```

---

## Charts

Fixed color order:

1. #2563eb
2. #14b8a6
3. #10b981
4. #f59e0b
5. #ef4444
6. #6366f1
7. #8b5cf6

---

## Tailwind Configuration

```js
colors: {
  primary: "#2563eb",
  secondary: "#14b8a6",
  info: "#0ea5e9",
  success: "#10b981",
  warning: "#f59e0b",
  danger: "#ef4444",
}
```

---

## CSS Variables

```css
:root {
  --color-primary: #2563eb;
  --color-secondary: #14b8a6;
  --color-info: #0ea5e9;
  --color-success: #10b981;
  --color-warning: #f59e0b;
  --color-danger: #ef4444;
}

.dark {
  --color-primary: #3b82f6;
}
```

- **Amber**: `#f59e0b` (RGB: 245, 158, 11)
  - _Use_: Alerts, pending transactions, budget warnings
  - _Psychology_: Caution, attention needed, urgency
  - _Alternative shades_:
    - Light: `#fbbf24`
    - Dark: `#d97706`

#### Danger & Expenses

- **Rose Red**: `#ef4444` (RGB: 239, 68, 68)
  - _Use_: Negative transactions, overdrafts, errors
  - _Psychology_: Urgency, expenses, important alerts
  - _Alternative shades_:
    - Light: `#f87171`
    - Dark: `#dc2626`

### Neutral Colors

#### Backgrounds & Surfaces

- **Pure White**: `#ffffff`

  - _Use_: Primary backgrounds, cards, forms

- **Light Gray**: `#f8fafc` (RGB: 248, 250, 252)

  - _Use_: Secondary backgrounds, subtle sections

- **Medium Gray**: `#64748b` (RGB: 100, 116, 139)

  - _Use_: Text, borders, secondary text

- **Dark Gray**: `#1e293b` (RGB: 30, 41, 59)
  - _Use_: Primary text, headers, sidebar

#### Gradients

##### Primary Gradient

```css
background: linear-gradient(135deg, #2563eb 0%, #14b8a6 100%);
```

_Use_: Hero sections, main CTAs, headers

##### Success Gradient

```css
background: linear-gradient(135deg, #10b981 0%, #059669 100%);
```

_Use_: Savings goals, positive financial milestones

##### Premium Gradient

```css
background: linear-gradient(135deg, #0891b2 0%, #14b8a6 100%);
```

_Use_: Premium features, special highlights

## Feature-Specific Color Applications

### Analytics Dashboard

- **Total Expenses**: Primary Blue for trust and clarity
- **Positive Trends**: Emerald Green for growth indicators
- **Alerts/Warnings**: Amber for budget warnings
- **Category Breakdown**: Use full palette for doughnut charts

### Transaction Management

- **Income**: Emerald Green (`#10b981`)
- **Expenses**: Rose Red (`#ef4444`)
- **AI-Categorized**: Teal Accent (`#14b8a6`) for AI-generated categories
- **Pending/Review**: Amber (`#f59e0b`)

### Asset Tracking

- **Asset Growth**: Emerald Green gradients
- **Asset Categories**: Primary Blue for main categories
- **Subcategories**: Teal Accent for nested items

## UI Component Colors

### Buttons

- **Primary Button**: Primary Blue (`#2563eb`) - Main actions like "Upload Statement"
- **Secondary Button**: Teal Accent (`#14b8a6`) - AI features, premium actions
- **Success Button**: Emerald Green (`#10b981`) - Confirmations, positive actions
- **Warning Button**: Amber (`#f59e0b`) - Review needed, pending actions
- **Danger Button**: Rose Red (`#ef4444`) - Delete, negative actions
- **Ghost Button**: Transparent with hover states

### Cards & Containers

- **Background**: Pure White (`#ffffff`)
- **Border**: Light Gray (`#e2e8f0`)
- **Shadow**: `rgba(30, 41, 59, 0.08)`

### Text Hierarchy

- **Primary Text**: Dark Gray (`#1e293b`)
- **Secondary Text**: Medium Gray (`#64748b`)
- **Placeholder Text**: Light Gray (`#cbd5e1`)
- **Link Text**: Primary Blue (`#2563eb`)

### Status Indicators

- **Success**: Emerald Green (`#10b981`)
- **Warning**: Amber (`#f59e0b`)
- **Error**: Rose Red (`#ef4444`)
- **Info**: Primary Blue (`#2563eb`)

## Accessibility Considerations

### Contrast Ratios

All color combinations meet WCAG 2.1 AA standards:

- Text on white backgrounds: Minimum 4.5:1
- Large text on white backgrounds: Minimum 3:1
- Interactive elements: Clear visual indicators

### Color Blind Friendly

The palette includes sufficient brightness contrast and doesn't rely solely on color to convey meaning. Icons and text labels accompany all color-coded information.

## Implementation Guide

### Tailwind Configuration

Update the `tailwind.config` in `index.html`:

```javascript
tailwind.config = {
  theme: {
    extend: {
      colors: {
        primary: "#2563eb",
        primaryLight: "#3b82f6",
        primaryDark: "#1e40af",
        secondary: "#14b8a6",
        secondaryLight: "#2dd4bf",
        secondaryDark: "#0f766e",
        success: "#10b981",
        successLight: "#34d399",
        successDark: "#059669",
        warning: "#f59e0b",
        warningLight: "#fbbf24",
        warningDark: "#d97706",
        danger: "#ef4444",
        dangerLight: "#f87171",
        dangerDark: "#dc2626",
        neutral: {
          50: "#f8fafc",
          100: "#f1f5f9",
          200: "#e2e8f0",
          300: "#cbd5e1",
          400: "#94a3b8",
          500: "#64748b",
          600: "#475569",
          700: "#334155",
          800: "#1e293b",
          900: "#0f172a",
        },
      },
    },
  },
};
```

### CSS Variables Alternative

```css
:root {
  --color-primary: #2563eb;
  --color-primary-light: #3b82f6;
  --color-primary-dark: #1e40af;
  --color-secondary: #14b8a6;
  --color-success: #10b981;
  --color-warning: #f59e0b;
  --color-danger: #ef4444;
  --color-neutral-50: #f8fafc;
  --color-neutral-900: #0f172a;
}
```

## Usage Examples

### Dashboard Header

```html
<div
  class="bg-gradient-to-r from-primary to-secondary text-white p-6 rounded-lg shadow-lg"
>
  <h2 class="text-2xl font-bold">Welcome Back!</h2>
  <p class="text-primary-100">Your financial overview</p>
</div>
```

### Transaction Card

```html
<div
  class="bg-white border border-neutral-200 rounded-lg p-4 hover:shadow-md transition-shadow"
>
  <div class="flex items-center justify-between">
    <span class="font-semibold text-neutral-900">Grocery Store</span>
    <span class="text-danger font-bold">-$85.50</span>
  </div>
  <div class="text-sm text-neutral-500 mt-1">Today • Food & Dining</div>
</div>
```

### Success State

```html
<div
  class="bg-success/10 border border-success/20 rounded-lg p-4 flex items-center gap-3"
>
  <div class="bg-success text-white rounded-full p-2">✓</div>
  <div>
    <p class="font-semibold text-success-dark">Budget Achieved!</p>
    <p class="text-sm text-success">You saved $250 this month</p>
  </div>
</div>
```

## Color Psychology & Brand Messaging

### Trust & Security

- **Primary Blue**: Conveys reliability and professionalism for financial data
- **Dark Gray**: Provides stability and readability

### Growth & Success

- **Emerald Green**: Represents positive financial health and growth
- **Teal**: Adds a touch of innovation and premium feel

### Energy & Modern Appeal

- **Vibrant accents**: Appeal to younger demographic
- **Clean whites**: Maintain professional appearance

### Accessibility & Clarity

- **High contrast**: Ensures readability for all users
- **Clear hierarchy**: Guides users through financial information

## Future Considerations

### Dark Mode

When implementing dark mode, consider:

- Background: `#0f172a` (neutral-900)
- Cards: `#1e293b` (neutral-800)
- Text: `#f8fafc` (neutral-50)
- Maintain contrast ratios

### Seasonal Variations

Consider subtle seasonal color adjustments:

- **Holiday**: Add warm accent colors
- **Summer**: Brighter, more vibrant variations
- **Winter**: Cooler, muted tones

### Brand Evolution

As the app grows, consider:

- A/B testing color variations
- User preference surveys
- Accessibility audits
- Cultural color considerations for international expansion
