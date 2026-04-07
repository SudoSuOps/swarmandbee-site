# /eval Page Design Spec

**Date**: 2026-04-05
**Status**: Approved
**URL**: swarmandbee.ai/eval/

## Purpose

Public-facing evaluation methodology page showing the scientific rigor behind Swarm & Bee's scoring system. Layered for two audiences: buyers (trust) and technical peers (methodology). Glass wall approach — transparent at every depth.

## Design System

Matches existing site: dark editorial (Cormorant Garamond + JetBrains Mono, gold #d4a017, bg #04040a). Reuses all CSS patterns from about/index.html: nav, hero, section-markers, prose, pull-quotes, data-callouts, process-flow steps.

## Sections

### 1. Hero + Live Stats Bar
- Label: "EVALUATION METHODOLOGY"
- H1: "We don't just score. We *prove* the score."
- Sub: "Three judges. Five dimensions. Every improvement tested against ground truth before it touches production."
- Live stats bar: 4 metrics fetched from deed API (total deeds, agreement rate, dimensions, judges)

### 2. The Thesis (01)
- Pull quote: "A single score is an appraisal. Five dimension scores are an inspection report."
- Prose explaining the CRE framing
- Data callout: 5-dimension corpus baseline with bar visualization

### 3. The Experiments (02)
- 3 experiment cards with summary (buyer-facing) + expandable detail (technical)
- Each card: experiment name, status badge, one-line question, key result, expandable methodology
- EXP-001: Position Bias — NO BIAS DETECTED
- EXP-002: Few-Shot Calibration — NO ACTION
- EXP-003: Per-Dimension Scoring — VALIDATING

### 4. The Protocol (03)
- 5-step process flow: Signal → Plan → Test → Gate → Document
- Pull quote about publishing negative results

### 5. Footer CTA (04)
- Links to /deed and /shop

## Data Sources

- Live stats: `https://swarmandbee.ai/deed/api/energy` (total_deeds field)
- Everything else: static HTML, updated when new experiments complete

## Technical

- Single file: eval/index.html
- No build step, no framework
- CSS inline (matches all other pages)
- One fetch() call on load for the stats bar
- Deploy via SCP to bee@192.168.0.173:/home/bee/swarmandbee/html/eval/

## Meta Tags

- Title: "Evaluation Methodology — Swarm & Bee"
- Description: "Every score is tested. Position bias, calibration, per-dimension CoT — 600+ pair studies with published results. See the science behind Royal Jelly."
- OG/Twitter cards, canonical, JSON-LD SchemaOrg
