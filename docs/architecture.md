# Module 1 - AI Drug Recommendation System Architecture

## System Overview

AI-powered Drug Recommendation System that provides alternative medicine suggestions, side-effect predictions, drug interaction checking, and personalized recommendations using NLP and ML.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE LAYER                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐    │
│  │Drug Search│  │Alternative│  │Side-Effect│  │Interaction Check│   │
│  │   UI     │  │Suggest UI │  │Warning UI │  │      UI         │    │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └───────┬──────────┘    │
└───────┼─────────────┼─────────────┼─────────────────┼──────────────┘
        │             │             │                 │
┌───────┼─────────────┼─────────────┼─────────────────┼──────────────┐
│       │     API GATEWAY (Flask/FastAPI)              │              │
│  ┌────┴─────────────┴─────────────┴─────────────────┴──────────┐   │
│  │  /search    /recommend    /side-effects    /interactions     │   │
│  │  /alternatives    /personalized    /health                    │   │
│  └───────────────────────────┬──────────────────────────────────┘   │
└──────────────────────────────┼─────────────────────────────────────┘
                               │
┌──────────────────────────────┼─────────────────────────────────────┐
│                RECOMMENDATION ENGINE LAYER                          │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌──────────────────┐   │
│  │   NLP     │ │  Content  │ │  Side-Eff │ │   Interaction    │   │
│  │Processor  │ │ Recommender│ │ Predictor │ │    Checker       │   │
│  │(TF-IDF,   │ │(Cos Sim,  │ │(ML/Dict)  │ │ (Rule-based)     │   │
│  │ Tokenizer)│ │  Rating)  │ │           │ │                  │   │
│  └─────┬─────┘ └─────┬─────┘ └─────┬─────┘ └────────┬─────────┘   │
└────────┼─────────────┼─────────────┼────────────────┼─────────────┘
         │             │             │                │
┌────────┼─────────────┼─────────────┼────────────────┼─────────────┐
│        │        DATA & KNOWLEDGE LAYER               │             │
│  ┌─────┴─────────┐ ┌──────────────┐ ┌──────────────┐ │             │
│  │  Drug Dataset  │ │  Knowledge   │ │  Interaction │ │             │
│  │ (CSV/SQLite)   │ │    Base      │ │    Graph     │ │             │
│  │ - Reviews      │ │ - Side Effects│ │ - Drug Pairs │ │             │
│  │ - Ratings      │ │ - Alternatives│ │ - Risk Levels│ │             │
│  │ - Conditions   │ │ - Categories  │ │              │ │             │
│  └────────────────┘ └──────────────┘ └──────────────┘ │             │
└─────────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
User Input (Medicine Name)
        │
        ▼
┌─────────────────┐
│  NLP Processing │──► Tokenization → TF-IDF → Drug Matching
└────────┬────────┘
         │
         ▼
┌──────────────────────┐
│ Recommendation Engine│──► Content-Based Filtering → Similar Drugs
└────────┬─────────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌──────────┐
│Side-Eff│ │Interaction│
│Predict │ │  Check    │
└───┬────┘ └────┬─────┘
    │           │
    ▼           ▼
┌────────────────────────┐
│   Recommendation List   │
│ - Safer Alternatives    │
│ - Side-Effect Warnings  │
│ - Interaction Alerts    │
└────────────────────────┘
```

## Module Dependencies

```
Module 1 (Architecture)
    │
    ▼
Module 2 (Environment Setup)
    │
    ▼
Module 3 (Dataset Collection)
    │
    ▼
Module 4 (Data Processing)
    │
    ▼
Module 5 (NLP Processing)
    │
    ├──────────────┐
    ▼              ▼
Module 6     Module 7
(Recommend)  (Alternatives)
    │              │
    └──────┬───────┘
           ▼
Module 8 (Side Effects)
    │
    ▼
Module 9 (Interactions)
    │
    ▼
Module 10 (Personalized)
    │
    ▼
Module 11 (Dashboard)
    │
    ▼
Module 12 (Database)
    │
    ▼
Module 13 (APIs)
    │
    ▼
Module 14 (Testing)
    │
    ▼
Module 15 (Deployment)
```

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit / React |
| Backend API | Flask / FastAPI |
| NLP | TF-IDF, NLTK, spaCy, Transformers |
| ML | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Database | SQLite / SQLAlchemy |
| Visualization | Matplotlib, Seaborn |
| Deployment | Docker, Streamlit Cloud |

## Key Features

1. **Medicine Search** - NLP-powered drug lookup with semantic matching
2. **Alternative Suggestion** - Same-therapy, same-salt, affordable substitutes
3. **Side-Effect Prediction** - ML-based risk analysis for common drugs
4. **Interaction Checking** - Rule-based detection of dangerous drug pairs
5. **Personalized Recommendations** - Patient-specific adaptation (age, allergies, conditions)

---
*Module 1 Deliverable: Project Architecture*
