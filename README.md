# eKantipur Data Scraper - Audio Bee Assessment

This repository contains the practical screening submission for the **Data Extraction Intern** role at Audio Bee, developed by **Prem Rawal**.

## 🚀 Overview
A robust, highly reliable automated web scraper built using Python and the **Playwright Sync API** to extract structured editorial payloads from [eKantipur](https://ekantipur.com). Dependency management and environment isolation are handled entirely via [`uv`](https://astral.sh/uv) for lightning-fast, reproducible execution.

### **Core Extraction Tasks:**
* **Task 1 (Entertainment News):** Direct routing to the `/entertainment` endpoint to extract the top 5 article headlines, authors, and absolute lazy-loaded image links (`data-src` fallback logic). Missing authors are dynamically formatted strictly as `null`.
* **Task 2 (Cartoon of the Day):** Automated retrieval of the daily editorial cartoon ("व्यंग्यचित्र") from the homepage, capturing the asset link, native caption, and cartoonist mapping.

## 🛠️ Technical Implementation Highlights
* **Token-Efficient Selectors:** Prioritizes native, manually inspected CSS container classes (`div.category`) over fragile, brittle absolute XPaths to guarantee enterprise-grade maintenance stability.
* **Devanagari Script Preservation:** Configured native UTF-8 JSON encoding (`ensure_ascii=False`) to naturally render written Nepali strings without escape sequence corruption.
* **Agentic AI Methodology:** Leveraged Cursor IDE iteratively via targeted, step-by-step structural prompts while utilizing live DOM agentic fetching to construct dynamic container targets.

## 💻 Local Execution Guide

### **Prerequisites**
Ensure you have the `uv` package manager installed globally.

### **Run the Scraper**
Execute the automation pipeline directly from the terminal:
```bash
uv run python scraper.py