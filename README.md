# Scholara: Explainable Adaptive Practice

Scholara is a local adaptive practice app for a prepared probability lecture. It estimates mastery of individual concepts, uses a prerequisite map to select what to practise, explains its selections, and saves progress.

This project demonstrates **Bayesian Knowledge Tracing (BKT)** combined with **prerequisite-aware planning**, comparing its effectiveness against baseline policies in a controlled simulation.

---

## Table of Contents

1. [The Problem & Objectives](#the-problem--objectives)
2. [Key Features](#key-features)
3. [How It Works (Methods)](#how-it-works-methods)
4. [Experimental Design](#experimental-design)
5. [Installation & Usage](#installation--usage)
6. [Project Structure](#project-structure)
7. [Results & Limitations](#results--limitations)
8. [References & Documentation](#references--documentation)

---

## The Problem & Objectives

A fixed-order quiz gives everyone the same path. It may spend time on familiar material or ask about an advanced topic while a prerequisite is weak. Furthermore, raw accuracy cannot distinguish a correct guess from true understanding, or an incorrect slip from a lack of understanding.

**Scholara addresses this by:**

- Building a probabilistic learner model (BKT) to track the probability of mastery.
- Making prerequisite-aware question selection understandable to the learner.
- Comparing it against fixed-order and weakest-first selection policies.
- Assessing both efficiency and false declarations of mastery (premature completion).

_Note: This project does not invent BKT; its contribution is the controlled comparison of selection policies and the explainability of the tutor's decisions._

---

## Key Features

- **Bayesian Knowledge Tracing:** Tracks a probability estimate for each concept, accounting for guesses, slips, and learning.
- **Prerequisite Graph:** A directed acyclic graph (DAG) ensures foundational concepts are practised before dependent ones.
- **Adaptive Selection Policy:** Selects the weakest _eligible_ concept (where all prerequisites are ≥ 0.90 mastery).
- **Explainable AI:** The interface shows "Why this question?" panels, explaining the agent's selections based on current estimates and prerequisite relationships.
- **Session Persistence:** Save and resume progress via local JSON files.
- **Streamlit Interface:** A lightweight local UI for practising the prepared probability lecture.

---

## How It Works (Methods)

### 1. Bayesian Knowledge Tracing (BKT)

For each concept, Scholara tracks the probability that the learner has mastered it. True mastery cannot be directly observed; the tutor only sees answers.

- **Parameters:** Initial mastery (0.30), guess (0.25), slip (0.10), learning (0.15), no forgetting.
- **Update Rule:** After an answer, Bayes' rule calculates the observation posterior, followed by a learning adjustment. This updated mastery becomes the prior for the next question.

### 2. The Prerequisite Graph

The graph defines the teaching order. An arrow `A → B` means Scholara treats A as a direct instructional prerequisite for practising B.

- **Frozen Model (prerequisites-v1):** Contains 8 concepts and 11 edges (e.g., `conditional_probability → bayes_theorem`).
- **Traversal:** Backward breadth-first search finds all prerequisites for a target, and topological sorting establishes the order.

### 3. Selection Policies

The app uses a **prerequisite-aware policy**. After one diagnostic question per required concept:

1.  It considers concepts with estimates below 0.90.
2.  A concept is eligible only if **all its direct prerequisites** have estimates ≥ 0.90.
3.  It chooses the eligible concept with the **lowest** estimate (ties follow a fixed concept order).

_The simulator also implements two baselines for comparison: **Fixed-order** (first below-threshold in topological order) and **Weakest-first** (lowest estimate without checking prerequisites)._

---

## Experimental Design

Because the app uses assumed parameters, a simulator was built to evaluate policy performance under controlled conditions.

- **Simulated Students:** Hidden binary mastery state (yes/no) that the tutor cannot see. Initialized at 0.30 only if true prerequisites are mastered.
- **Response & Learning:** Answers correctly 90% of the time if mastered, 25% if unmastered. Learning occurs with probability 0.15, reduced by a penalty factor `r` (0.25, 0.50, 1.00) if true prerequisites are unmastered.
- **Final Evaluation:** 200 simulated students × 3 prerequisite-effect settings (`r`) × 3 policies = **1,800 sessions**.
- **Uncertainty:** 2,000 paired bootstrap resamples to quantify sampling uncertainty.

---

## Installation & Usage

### Prerequisites

- Python 3.9+
- Streamlit

### Setup

1. Clone the repository:

   ```bash
   git clone <your-repo-url>
   cd Scholara

   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -e .
   python -m streamlit run streamlit_app.py
   ```
