# Moni Design System - Modern Financial Management

## Overview

A comprehensive design system for Moni, a FastAPI-based expense management application with AI-powered transaction categorization. This system combines modern aesthetics with functional clarity to create an engaging user experience for financial management, analytics, and asset tracking.

## Design Principles

### 1. Trust & Security

- **Primary Blue** as the foundation conveys reliability for financial data
- **Clean, organized layouts** for transaction management and analytics
- **Consistent patterns** across API responses and frontend display
- **Repository pattern** visual consistency in data presentation

### 2. Energy & Modern Appeal

- **Vibrant accents** (Teal, Emerald) for AI-powered features
- **Smooth animations** for analytics dashboard interactions
- **Contemporary typography** and spacing for modern web standards
- **Single-page application** feel with seamless section transitions

### 3. Accessibility & Inclusivity

- **WCAG 2.1 AA compliant** contrast ratios for financial data readability
- **Color-blind friendly** indicators for transaction categories
- **Keyboard navigation** support for all interactive elements
- **Loading states** and error handling for all data operations

### 4. Financial Clarity

- **Clear hierarchy** for multi-layered asset categories
- **Visual indicators** for AI-categorized vs manually categorized transactions
- **Intuitive color coding** for expense vs income differentiation
- **Analytics visualization** support for 12-month and 3-month trends

## Color System

### Core Brand Colors

```css
/* Primary - Brand Identity */
--color-primary: #2563eb;
--color-primary-light: #3b82f6;
--color-primary-dark: #1e40af;

/* Secondary - Innovation & AI */
--color-secondary: #14b8a6;
--color-secondary-light: #2dd4bf;
--color-secondary-dark: #0f766e;

/* Info - Neutral System Messaging */
--color-info: #0ea5e9;
--color-info-light: #38bdf8;
--color-info-dark: #0369a1;
```

### Financial Semantics

```css
/* Success (Income / Growth) */
--color-success: #10b981;

/* Warning (Pending / Review) */
--color-warning: #f59e0b;

/* Danger (Expense / Errors) */
--color-danger: #ef4444;
--color-danger-text: #dc2626;
```

### Neutral Scale

```css
--color-neutral-50: #f8fafc;
--color-neutral-100: #f1f5f9;
--color-neutral-200: #e2e8f0;
--color-neutral-300: #cbd5e1;
--color-neutral-400: #94a3b8;
--color-neutral-500: #64748b;
--color-neutral-600: #475569;
--color-neutral-700: #334155;
--color-neutral-800: #1e293b;
--color-neutral-900: #0f172a;
```

### Light Mode

- **Background**: `neutral-50` (`#f8fafc`)
- **Cards**: `#ffffff`
- **Text**: `neutral-800` (`#1e293b`)
- **Secondary Text**: `neutral-500` (`#64748b`)

### Dark Mode

- **Background**: `neutral-900` (`#0f172a`)
- **Cards**: `neutral-800` (`#1e293b`)
- **Text**: `neutral-50` (`#f8fafc`)
- **Links/Highlights**: `#3b82f6`

### Semantic Mapping

- **Income**: Success (`#10b981`)
- **Expenses**: Danger (`#ef4444`)
- **Savings**: Success (`#10b981`)
- **Budget Alerts**: Warning (`#f59e0b`)
- **AI Features**: Secondary (`#14b8a6`)
- **Info/System**: Info (`#0ea5e9`)

## Typography System

### Font Stack

```css
font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
  "Helvetica Neue", Arial, sans-serif;
```

### Type Scale

```css
/* Mobile */
.text-xs {
  font-size: 0.75rem;
  line-height: 1rem;
} /* 12px */
.text-sm {
  font-size: 0.875rem;
  line-height: 1.25rem;
} /* 14px */
.text-base {
  font-size: 1rem;
  line-height: 1.5rem;
} /* 16px */
.text-lg {
  font-size: 1.125rem;
  line-height: 1.75rem;
} /* 18px */
.text-xl {
  font-size: 1.25rem;
  line-height: 1.75rem;
} /* 20px */
.text-2xl {
  font-size: 1.5rem;
  line-height: 2rem;
} /* 24px */
.text-3xl {
  font-size: 1.875rem;
  line-height: 2.25rem;
} /* 30px */

/* Desktop enhancements */
@media (min-width: 768px) {
  .text-2xl {
    font-size: 1.875rem;
  } /* 30px */
  .text-3xl {
    font-size: 2.25rem;
  } /* 36px */
  .text-4xl {
    font-size: 3rem;
  } /* 48px */
}
```

### Font Weights

```css
.font-normal {
  font-weight: 400;
} /* Body text */
.font-medium {
  font-weight: 500;
} /* Subheadings */
.font-semibold {
  font-weight: 600;
} /* Headings */
.font-bold {
  font-weight: 700;
} /* Emphasis */
```

## Spacing System

### Base Unit: 4px

```css
/* Spacing Scale */
.space-1 {
  padding: 0.25rem;
} /* 4px */
.space-2 {
  padding: 0.5rem;
} /* 8px */
.space-3 {
  padding: 0.75rem;
} /* 12px */
.space-4 {
  padding: 1rem;
} /* 16px */
.space-5 {
  padding: 1.25rem;
} /* 20px */
.space-6 {
  padding: 1.5rem;
} /* 24px */
.space-8 {
  padding: 2rem;
} /* 32px */
.space-10 {
  padding: 2.5rem;
} /* 40px */
.space-12 {
  padding: 3rem;
} /* 48px */
```

### Layout Grid

```css
.container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 1rem;
}

.grid {
  display: grid;
  gap: 1.5rem;
}

.grid-cols-1 {
  grid-template-columns: 1fr;
}
.grid-cols-2 {
  grid-template-columns: repeat(2, 1fr);
}
.grid-cols-3 {
  grid-template-columns: repeat(3, 1fr);
}
.grid-cols-4 {
  grid-template-columns: repeat(4, 1fr);
}

@media (min-width: 768px) {
  .md\\:grid-cols-2 {
    grid-template-columns: repeat(2, 1fr);
  }
  .md\\:grid-cols-3 {
    grid-template-columns: repeat(3, 1fr);
  }
  .md\\:grid-cols-4 {
    grid-template-columns: repeat(4, 1fr);
  }
}
```

## Component Library

### 1. Dashboard Cards

```html
<!-- Financial Summary Card -->
<div class="card-modern p-6">
  <div class="flex items-center justify-between mb-4">
    <h3 class="text-lg font-semibold text-neutral-900">Total Balance</h3>
    <span class="status-badge success">● Active</span>
  </div>
  <div class="text-3xl font-bold text-brand mb-2">$12,450.75</div>
  <div class="text-sm text-neutral-500 flex items-center gap-2">
    <span class="text-success">↑ 2.3%</span>
    <span>vs last month</span>
  </div>
</div>

<!-- Expense Alert Card -->
<div class="card-modern p-6 border-l-4 border-warning">
  <div class="flex items-center gap-3 mb-3">
    <div class="bg-warning/10 p-2 rounded-lg">⚠️</div>
    <h3 class="text-lg font-semibold text-neutral-900">Budget Alert</h3>
  </div>
  <p class="text-neutral-600 mb-3">You've used 85% of your dining budget</p>
  <button class="btn-secondary text-sm">Review Budget</button>
</div>
```

### 2. Transaction List

```html
<div class="space-y-3">
  <!-- Transaction Item -->
  <div class="card-modern p-4 hover:shadow-lg transition-all cursor-pointer">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="bg-brand/10 p-2 rounded-lg text-brand">💳</div>
        <div>
          <div class="font-semibold text-neutral-900">Grocery Store</div>
          <div class="text-sm text-neutral-500">Today • 2:30 PM</div>
        </div>
      </div>
      <div class="text-right">
        <div class="font-bold text-danger">-$85.50</div>
        <div class="text-xs text-neutral-400">Food & Dining</div>
      </div>
    </div>
  </div>

  <!-- Income Transaction -->
  <div class="card-modern p-4 hover:shadow-lg transition-all cursor-pointer">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="bg-success/10 p-2 rounded-lg text-success">💰</div>
        <div>
          <div class="font-semibold text-neutral-900">Salary Deposit</div>
          <div class="text-sm text-neutral-500">Yesterday • 9:00 AM</div>
        </div>
      </div>
      <div class="text-right">
        <div class="font-bold text-success">+$3,200.00</div>
        <div class="text-xs text-neutral-400">Income</div>
      </div>
    </div>
  </div>
</div>
```

### 3. Action Buttons

```html
<!-- Primary Action -->
<button class="btn-primary w-full">
  <span class="flex items-center justify-center gap-2">
    <span>➕</span>
    <span>Add Transaction</span>
  </span>
</button>

<!-- Success Action -->
<button class="btn-success">
  <span>✓ Save Changes</span>
</button>

<!-- Gradient Action (Premium) -->
<button
  class="w-full py-3 px-6 rounded-lg font-semibold text-white gradient-premium hover:opacity-90 transition-all"
>
  Upgrade to Premium
</button>
```

### 4. Form Elements

```html
<!-- Input Group -->
<div class="space-y-2">
  <label class="text-sm font-medium text-neutral-700">Amount</label>
  <div class="relative">
    <span class="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-500"
      >$</span
    >
    <input type="number" class="input-modern pl-8" placeholder="0.00" />
  </div>
</div>

<!-- Select Input -->
<div class="space-y-2">
  <label class="text-sm font-medium text-neutral-700">Category</label>
  <select class="input-modern">
    <option>Food & Dining</option>
    <option>Transportation</option>
    <option>Entertainment</option>
  </select>
</div>
```

### 5. Status Indicators

```html
<!-- Budget Status -->
<div class="flex gap-2 flex-wrap">
  <span class="status-badge success">On Track</span>
  <span class="status-badge warning">Near Limit</span>
  <span class="status-badge danger">Over Budget</span>
  <span class="status-badge info">Under Review</span>
</div>

<!-- Progress Bar -->
<div class="w-full bg-neutral-200 rounded-full h-2.5">
  <div
    class="bg-gradient-to-r from-primary to-secondary h-2.5 rounded-full"
    style="width: 65%"
  ></div>
</div>
```

## Visual Effects

### Shadows

```css
/* Subtle (Cards) */
.shadow-sm {
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
}

/* Medium (Hover States) */
.shadow-md {
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

/* Strong (Modals) */
.shadow-lg {
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
}

/* Premium (Highlights) */
.shadow-xl {
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
}
```

### Gradients

```html
<!-- Header Gradient -->
<div
  class="bg-gradient-to-r from-primary to-secondary text-white p-8 rounded-xl"
>
  <h1 class="text-3xl font-bold mb-2">Financial Overview</h1>
  <p class="opacity-90">Track your spending and savings</p>
</div>

<!-- Success Gradient -->
<div
  class="bg-gradient-to-br from-success to-success-dark text-white p-6 rounded-lg"
>
  <div class="text-2xl font-bold">🎉 Budget Achieved!</div>
  <div class="text-sm opacity-90 mt-1">You saved $500 this month</div>
</div>
```

### Animations

```css
/* Fade In */
.animate-fade-in {
  animation: fadeIn 0.3s ease-out;
}

/* Slide Up */
.animate-slide-up {
  animation: slideUp 0.4s ease-out;
}

/* Bounce (for CTAs) */
.animate-bounce-subtle {
  animation: bounce-subtle 2s ease-in-out infinite;
}

@keyframes bounce-subtle {
  0%,
  100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-4px);
  }
}
```

## Layout Patterns

### 1. Dashboard Layout

```html
<div class="flex h-screen bg-gray-50">
  <!-- Sidebar -->
  <aside
    class="w-64 bg-white border-r border-gray-200 h-screen flex flex-col fixed left-0 top-0 z-40 md:translate-x-0 transition-transform duration-300"
    id="sidebar"
  >
    <!-- Sidebar Header -->
    <div
      class="h-16 flex items-center px-6 border-b border-gray-200 bg-gradient-to-r from-blue-600 to-blue-700"
    >
      <div class="flex items-center gap-2">
        <div
          class="w-8 h-8 bg-white/20 rounded-lg flex items-center justify-center"
        >
          <span class="text-white font-bold">E</span>
        </div>
        <div>
          <h1 class="text-white text-lg font-bold">Moni</h1>
          <p class="text-blue-100 text-xs">AI-Powered Dashboard</p>
        </div>
      </div>
    </div>

    <!-- Navigation -->
    <nav class="flex-1 overflow-y-auto py-4">
      <!-- Nav items with active states -->
    </nav>

    <!-- User Section -->
    <div class="p-4 border-t border-gray-200 bg-gray-50">
      <!-- User profile -->
    </div>
  </aside>

  <!-- Mobile Overlay -->
  <div
    id="mobile-overlay"
    class="fixed inset-0 bg-black/50 z-30 hidden md:hidden"
  ></div>

  <!-- Main Content -->
  <main class="flex-1 md:ml-96 md:mr-8">
    <!-- Mobile Header (hidden on desktop) -->
    <header
      class="md:hidden h-16 bg-white border-b border-gray-200 flex items-center justify-between px-4 sticky top-0 z-20"
    >
      <!-- Mobile menu button -->
    </header>

    <!-- Content Area -->
    <div class="overflow-y-auto bg-gray-50">
      <div class="p-8 space-y-6">
        <!-- Content sections load here -->
      </div>
    </div>
  </main>

  <!-- Mobile FAB -->
  <button
    id="mobile-fab"
    class="fixed bottom-4 right-4 z-50 p-3 bg-blue-600 text-white rounded-full shadow-lg hover:bg-blue-700 transition-colors hidden md:hidden"
  >
    <!-- Hamburger menu -->
  </button>
</div>
```

### 2. Transaction Detail View

```html
<div class="card-modern max-w-2xl mx-auto">
  <div class="p-6 border-b border-neutral-200">
    <div class="flex items-center justify-between">
      <h2 class="text-2xl font-bold text-neutral-900">Transaction Details</h2>
      <button class="text-neutral-500 hover:text-neutral-900">✕</button>
    </div>
  </div>

  <div class="p-6 space-y-6">
    <!-- Amount Display -->
    <div class="text-center py-4 bg-neutral-50 rounded-lg">
      <div class="text-sm text-neutral-500 mb-1">Amount</div>
      <div class="text-3xl font-bold text-danger">-$85.50</div>
    </div>

    <!-- Details Grid -->
    <div class="grid grid-cols-2 gap-4">
      <div>
        <div class="text-sm text-neutral-500">Date</div>
        <div class="font-medium">Dec 15, 2024</div>
      </div>
      <div>
        <div class="text-sm text-neutral-500">Category</div>
        <div class="font-medium">Food & Dining</div>
      </div>
    </div>

    <!-- Actions -->
    <div class="flex gap-3">
      <button class="btn-primary flex-1">Edit</button>
      <button class="btn-danger flex-1">Delete</button>
    </div>
  </div>
</div>
```

## Responsive Design

### Breakpoints

```css
/* Mobile First */
/* Default: 0px - 767px */

/* Tablet */
@media (min-width: 768px) {
  /* Tablet styles */
}

/* Desktop */
@media (min-width: 1024px) {
  /* Desktop styles */
}

/* Large Desktop */
@media (min-width: 1280px) {
  /* Large screen styles */
}
```

### Mobile Navigation

```html
<!-- Mobile Header -->
<div class="md:hidden bg-white border-b border-neutral-200 p-4">
  <div class="flex items-center justify-between">
    <h1 class="text-xl font-bold text-brand">Moni</h1>
    <button id="mobile-menu-btn" class="text-neutral-700">
      <svg
        class="w-6 h-6"
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        <path
          stroke-linecap="round"
          stroke-linejoin="round"
          stroke-width="2"
          d="M4 6h16M4 12h16M4 18h16"
        ></path>
      </svg>
    </button>
  </div>
</div>

<!-- Mobile Menu (Hidden by default) -->
<div
  id="mobile-menu"
  class="hidden md:hidden bg-white border-b border-neutral-200"
>
  <nav class="p-4 space-y-2">
    <a href="#home" class="block p-3 rounded-lg hover:bg-neutral-50">🏠 Home</a>
    <a href="#transactions" class="block p-3 rounded-lg hover:bg-neutral-50"
      >💳 Transactions</a
    >
    <a href="#budget" class="block p-3 rounded-lg hover:bg-neutral-50"
      >📊 Budget</a
    >
  </nav>
</div>
```

## Implementation Checklist

### ✅ Phase 1: Foundation

- [ ] Add `color-variables.css` to project
- [ ] Update Tailwind config in `index.html`
- [ ] Create utility classes for colors
- [ ] Test contrast ratios for accessibility

### ✅ Phase 2: Component Updates

- [ ] Update sidebar with new colors
- [ ] Style dashboard cards
- [ ] Implement new button styles
- [ ] Update form elements

### ✅ Phase 3: Enhancements

- [ ] Add gradient backgrounds
- [ ] Implement hover states
- [ ] Add smooth transitions
- [ ] Create loading states

### ✅ Phase 4: Testing

- [ ] Cross-browser compatibility
- [ ] Mobile responsiveness
- [ ] Accessibility testing
- [ ] User feedback collection

## Quick Reference

### Color Codes

- **Primary**: `#2563eb`
- **Secondary**: `#14b8a6`
- **Success**: `#10b981`
- **Warning**: `#f59e0b`
- **Danger**: `#ef4444`

### Common Classes

```html
<!-- Buttons -->
btn-primary, btn-secondary, btn-success, btn-danger

<!-- Cards -->
card-modern

<!-- Text -->
text-brand, text-success, text-danger

<!-- Backgrounds -->
bg-brand, bg-success, bg-gradient-to-r

<!-- Status -->
status-badge success/warning/danger/info
```

### Spacing Scale

```html
p-2 (8px), p-4 (16px), p-6 (24px), p-8 (32px) m-2 (8px), m-4 (16px), m-6 (24px),
m-8 (32px) gap-2 (8px), gap-4 (16px), gap-6 (24px)
```

### Current Implementation Spacing

**Desktop Layout (768px+)**:

- **Sidebar**: `w-64` (256px) fixed width
- **Main Content Left Margin**: `md:ml-96` (384px) - provides 128px spacing from sidebar
- **Main Content Right Margin**: `md:mr-8` (32px) - prevents content touching right edge
- **Content Padding**: `p-8` (32px) - internal spacing within content area

**Mobile Layout (<768px)**:

- **Sidebar**: Hidden by default, accessible via hamburger menu
- **Content**: Full width with `px-4` (16px) padding
- **Header**: Sticky top with `h-16` (64px) height
- **FAB**: Fixed bottom-right for mobile menu access

This design system provides a comprehensive foundation for building a modern, accessible, and engaging financial management app that resonates with young adults while maintaining professional standards.
