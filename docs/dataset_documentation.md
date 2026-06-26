# Dataset Documentation

## Core Dataset: Criteo Uplift Dataset

### Why This Dataset Is Selected

This dataset is selected because it directly matches the business problem of marketing experimentation and advertising effectiveness.

It contains treatment/control style data, which makes it suitable for A/B testing, uplift modeling, and campaign incrementality analysis.

### What This Dataset Represents

Each row represents a user in an advertising experiment.

The dataset contains anonymized user/context features, whether the user was treated with advertising, and whether the user visited or converted.

### Important Features

| Feature | Meaning |
|---|---|
| treatment | Whether the user was part of the advertising treatment group |
| visit | Whether the user visited |
| conversion | Whether the user converted |
| f0, f1, ... | Anonymized user/context features used for modeling |
| exposure | Whether the user was actually exposed to ads, if available |

### Business Use

This dataset helps answer:

- Did advertising increase conversion?
- What is the conversion rate difference between treatment and control?
- Which users are more likely to respond positively to ads?
- Which users should not be targeted?
- How can marketing budget be optimized?

---

## Extension Dataset: Amazon Reviews 2023

### Why This Dataset Is Selected

Criteo does not contain text data. Amazon Reviews 2023 will be used later as a separate AI/NLP extension.

### Important Features

| Feature | Meaning |
|---|---|
| rating | Customer star rating |
| title | Review title |
| text | Full customer review text |
| helpful_vote | Number of helpful votes |
| asin | Product identifier |
| parent_asin | Parent product identifier |
| user_id | Anonymized reviewer ID |
| timestamp | Review time |
| verified_purchase | Whether the review came from a verified purchase |

### Business Use

This dataset helps answer:

- What are customers saying about products?
- Which reviews are negative?
- Can AI classify review sentiment?
- Can a deep learning model understand customer feedback?
- Can AI summarize customer pain points?

## Important Project Note

The two datasets are not forcefully joined.

Criteo is the core project dataset for marketing experimentation and uplift modeling.

Amazon Reviews 2023 is a clearly separate AI/NLP extension module for customer voice analysis.
