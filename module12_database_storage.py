"""
Module 12 - Database & Drug Storage
Store medicine data securely using SQLAlchemy.
Supports SQLite (default) and MySQL.

Models: Drug, SideEffect, Alternative, Interaction, RecommendationLog, InteractionLog, PatientProfile

MySQL Setup (run in MySQL Workbench):
  1. database/schema.sql         - creates database and tables
  2. database/import_data.sql    - imports knowledge base data
  3. python database/load_csv_to_mysql.py  - loads CSV dataset
"""

import os
import sys
import json
from datetime import datetime, date
from contextlib import contextmanager

import pandas as pd
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Text, DateTime,
    Date, ForeignKey, UniqueConstraint, func, and_, inspect
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship, Session

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_DIR = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_DIR, "drug_recommendation.db")

# MySQL connection – set MYSQL_URL env var or leave empty for SQLite
# Format: mysql+pymysql://user:password@host:port/database
MYSQL_URL = os.environ.get("MYSQL_URL", "")

sys.path.insert(0, BASE_DIR)

Base = declarative_base()


# ---------------------------------------------------------------------------
# ORM MODELS
# ---------------------------------------------------------------------------

class Drug(Base):
    __tablename__ = "drugs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, index=True)
    name_lower = Column(String(200), nullable=False, index=True)
    category = Column(String(100), default="Unknown")
    condition = Column(Text, default="")
    uses = Column(Text, default="")
    avg_rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    side_effects = relationship("SideEffect", back_populates="drug", cascade="all, delete-orphan")
    alternatives_from = relationship(
        "Alternative", foreign_keys="Alternative.drug_id",
        back_populates="drug", cascade="all, delete-orphan"
    )

    __table_args__ = (UniqueConstraint("name_lower", name="uq_drug_name"),)


class SideEffect(Base):
    __tablename__ = "side_effects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    drug_id = Column(Integer, ForeignKey("drugs.id", ondelete="CASCADE"), nullable=False)
    effect_name = Column(String(200), nullable=False)
    risk_score = Column(Float, default=0.0)
    source = Column(String(50), default="knowledge_base")

    drug = relationship("Drug", back_populates="side_effects")


class Alternative(Base):
    __tablename__ = "alternatives"

    id = Column(Integer, primary_key=True, autoincrement=True)
    drug_id = Column(Integer, ForeignKey("drugs.id", ondelete="CASCADE"), nullable=False)
    alternative_name = Column(String(200), nullable=False)
    confidence = Column(Float, default=0.0)

    drug = relationship("Drug", foreign_keys=[drug_id], back_populates="alternatives_from")

    __table_args__ = (
        UniqueConstraint("drug_id", "alternative_name", name="uq_alternative"),
    )


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    drug_a = Column(String(200), nullable=False, index=True)
    drug_b = Column(String(200), nullable=False, index=True)
    risk = Column(String(20), default="Moderate")
    effect = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (UniqueConstraint("drug_a", "drug_b", name="uq_interaction"),)


class RecommendationLog(Base):
    __tablename__ = "recommendation_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    input_drug = Column(String(200), nullable=False)
    recommended_drug = Column(String(200), nullable=False)
    recommendation_type = Column(String(50), default="alternative")
    confidence = Column(Float, default=0.0)
    patient_age = Column(Integer, nullable=True)
    patient_condition = Column(Text, default="")
    patient_allergy = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)


class InteractionLog(Base):
    __tablename__ = "interaction_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    drugs_checked = Column(Text, nullable=False)
    risk_found = Column(String(20), default="None")
    details = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)


class PatientProfile(Base):
    __tablename__ = "patient_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), default="Anonymous")
    age = Column(Integer, nullable=True)
    gender = Column(String(20), default="")
    weight = Column(Float, nullable=True)
    blood_group = Column(String(10), default="")
    allergies = Column(Text, default="")
    conditions = Column(Text, default="")
    medications = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------------------------------------------------------------------------
# DATABASE MANAGER
# ---------------------------------------------------------------------------

class DrugDatabase:
    def __init__(self, connection_string=None, db_path=None):
        if connection_string:
            self.connection_string = connection_string
            self.db_path = connection_string
            self.engine = create_engine(connection_string, echo=False)
        elif MYSQL_URL:
            self.connection_string = MYSQL_URL
            self.db_path = MYSQL_URL
            self.engine = create_engine(MYSQL_URL, echo=False)
        else:
            self.db_path = db_path or DB_PATH
            self.connection_string = f"sqlite:///{self.db_path}"
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            self.engine = create_engine(self.connection_string, echo=False)
        self.is_mysql = "mysql" in self.connection_string
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    @contextmanager
    def session(self):
        s = self.Session()
        try:
            yield s
            s.commit()
        except Exception:
            s.rollback()
            raise
        finally:
            s.close()

    # ----- Import helpers -----

    def import_from_knowledge_base(self):
        from models.drug_knowledge_base import (
            DRUG_CATEGORIES, DRUG_SIDE_EFFECTS, DRUG_ALTERNATIVES, DRUG_INTERACTIONS
        )
        with self.session() as s:
            count = 0
            for cat, drugs in DRUG_CATEGORIES.items():
                for drug_name in drugs:
                    existing = s.query(Drug).filter(Drug.name_lower == drug_name).first()
                    if not existing:
                        drug = Drug(
                            name=drug_name.title(),
                            name_lower=drug_name,
                            category=cat,
                        )
                        s.add(drug)
                        s.flush()
                        existing = drug
                        count += 1

                    for se_name in DRUG_SIDE_EFFECTS.get(drug_name, []):
                        exists = s.query(SideEffect).filter(
                            SideEffect.drug_id == existing.id,
                            SideEffect.effect_name == se_name
                        ).first()
                        if not exists:
                            s.add(SideEffect(drug_id=existing.id, effect_name=se_name, source="knowledge_base"))

                    for alt_name in DRUG_ALTERNATIVES.get(drug_name, []):
                        exists = s.query(Alternative).filter(
                            Alternative.drug_id == existing.id,
                            Alternative.alternative_name == alt_name
                        ).first()
                        if not exists:
                            alt_drug = s.query(Drug).filter(Drug.name_lower == alt_name).first()
                            same_cat = alt_drug is not None and alt_drug.category == existing.category
                            conf = 95.0 if same_cat else 85.0
                            s.add(Alternative(drug_id=existing.id, alternative_name=alt_name, confidence=conf))

            for (da, db_), info in DRUG_INTERACTIONS.items():
                existing = s.query(Interaction).filter(
                    Interaction.drug_a == da,
                    Interaction.drug_b == db_
                ).first()
                if not existing:
                    s.add(Interaction(
                        drug_a=da, drug_b=db_,
                        risk=info["risk"], effect=info["effect"]
                    ))
            return count

    def import_from_csv(self, csv_path=None):
        path = csv_path or os.path.join(DATA_DIR, "drugs_cleaned.csv")
        if not os.path.exists(path):
            print(f"  CSV not found: {path}")
            return 0
        df = pd.read_csv(path)
        with self.session() as s:
            count = 0
            for _, row in df.iterrows():
                name = str(row.get("drugName", "")).strip()
                if not name:
                    continue
                name_lower = name.lower()
                existing = s.query(Drug).filter(Drug.name_lower == name_lower).first()
                if existing:
                    if not existing.condition and "condition" in row:
                        existing.condition = str(row["condition"])
                    continue
                cond = str(row.get("condition", "")) if "condition" in row else ""
                drug = Drug(
                    name=name,
                    name_lower=name_lower,
                    condition=cond,
                    avg_rating=float(row.get("rating", 0)) if "rating" in row else 0.0,
                    review_count=1,
                )
                s.add(drug)
                count += 1
            return count

    # ----- Query methods -----

    def search_drugs(self, query):
        with self.session() as s:
            q = query.strip().lower()
            results = s.query(Drug).filter(Drug.name_lower.contains(q)).all()
            return [self._drug_to_dict(d) for d in results]

    def get_drug(self, name):
        with self.session() as s:
            drug = s.query(Drug).filter(Drug.name_lower == name.strip().lower()).first()
            return self._drug_to_dict(drug) if drug else None

    def get_side_effects(self, drug_id):
        with self.session() as s:
            results = s.query(SideEffect).filter(SideEffect.drug_id == drug_id).all()
            return [{"id": r.id, "effect_name": r.effect_name, "risk_score": r.risk_score, "source": r.source}
                    for r in results]

    def get_alternatives(self, drug_id):
        with self.session() as s:
            results = s.query(Alternative).filter(Alternative.drug_id == drug_id).all()
            return [{"id": a.id, "alternative_name": a.alternative_name, "confidence": a.confidence}
                    for a in results]

    def check_interaction(self, drug_a, drug_b):
        with self.session() as s:
            for d1, d2 in [(drug_a, drug_b), (drug_b, drug_a)]:
                result = s.query(Interaction).filter(
                    Interaction.drug_a == d1.strip().lower(),
                    Interaction.drug_b == d2.strip().lower()
                ).first()
                if result:
                    return {"id": result.id, "drug_a": result.drug_a, "drug_b": result.drug_b,
                            "risk": result.risk, "effect": result.effect}
            return None

    @staticmethod
    def _drug_to_dict(d):
        return {
            "id": d.id, "name": d.name, "name_lower": d.name_lower,
            "category": d.category, "condition": d.condition or "",
            "avg_rating": d.avg_rating, "review_count": d.review_count
        }

    def log_recommendation(self, input_drug, recommended_drug, rec_type="alternative",
                           confidence=0.0, patient_age=None, patient_condition="",
                           patient_allergy=""):
        with self.session() as s:
            log = RecommendationLog(
                input_drug=input_drug, recommended_drug=recommended_drug,
                recommendation_type=rec_type, confidence=confidence,
                patient_age=patient_age, patient_condition=patient_condition,
                patient_allergy=patient_allergy
            )
            s.add(log)

    def log_interaction_check(self, drugs_list, risk_found, details=""):
        with self.session() as s:
            log = InteractionLog(
                drugs_checked=", ".join(drugs_list),
                risk_found=risk_found, details=details
            )
            s.add(log)

    def save_patient_profile(self, **kwargs):
        with self.session() as s:
            profile = PatientProfile(**kwargs)
            s.add(profile)
            s.flush()
            return profile.id

    def get_patient_profiles(self):
        with self.session() as s:
            return s.query(PatientProfile).order_by(PatientProfile.created_at.desc()).all()

    def get_recommendation_logs(self, limit=20):
        with self.session() as s:
            return s.query(RecommendationLog).order_by(
                RecommendationLog.created_at.desc()
            ).limit(limit).all()

    def get_interaction_logs(self, limit=20):
        with self.session() as s:
            return s.query(InteractionLog).order_by(
                InteractionLog.created_at.desc()
            ).limit(limit).all()

    # ----- Stats -----

    def get_stats(self):
        with self.session() as s:
            return {
                "drugs": s.query(Drug).count(),
                "side_effects": s.query(SideEffect).count(),
                "alternatives": s.query(Alternative).count(),
                "interactions": s.query(Interaction).count(),
                "recommendation_logs": s.query(RecommendationLog).count(),
                "interaction_logs": s.query(InteractionLog).count(),
                "patient_profiles": s.query(PatientProfile).count(),
            }

    def export_to_dataframe(self, table_name):
        return pd.read_sql(f"SELECT * FROM {table_name}", self.engine)

    def reset_database(self):
        if self.is_mysql:
            with self.session() as s:
                s.execute("SET FOREIGN_KEY_CHECKS = 0")
                for table in reversed(Base.metadata.sorted_tables):
                    s.execute(table.delete())
                s.execute("SET FOREIGN_KEY_CHECKS = 1")
        else:
            Base.metadata.drop_all(self.engine)
            Base.metadata.create_all(self.engine)

    def close(self):
        self.engine.dispose()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def print_header(text):
    print(f"\n{'=' * 55}")
    print(f"  {text}")
    print(f"{'=' * 55}")


def cmd_init(db):
    print_header("INITIALIZING DATABASE")
    print(f"  Database: {db.db_path}")
    print(f"  Importing from knowledge base...")
    kb_count = db.import_from_knowledge_base()
    print(f"    Imported {kb_count} new drugs from knowledge base")
    print(f"  Importing from CSV dataset...")
    csv_count = db.import_from_csv()
    print(f"    Imported {csv_count} new drugs from CSV")
    stats = db.get_stats()
    print(f"\n  Database ready:")
    print(f"    Drugs:           {stats['drugs']}")
    print(f"    Side Effects:    {stats['side_effects']}")
    print(f"    Alternatives:    {stats['alternatives']}")
    print(f"    Interactions:    {stats['interactions']}")


def cmd_stats(db):
    stats = db.get_stats()
    print_header("DATABASE STATISTICS")
    print(f"  Database: {db.db_path}")
    print(f"  Drugs:              {stats['drugs']}")
    print(f"  Side Effects:       {stats['side_effects']}")
    print(f"  Alternatives:       {stats['alternatives']}")
    print(f"  Interactions:       {stats['interactions']}")
    print(f"  Recommendation Logs: {stats['recommendation_logs']}")
    print(f"  Interaction Logs:   {stats['interaction_logs']}")
    print(f"  Patient Profiles:   {stats['patient_profiles']}")


def cmd_search(db, query):
    results = db.search_drugs(query)
    print_header(f"SEARCH DRUGS: '{query}'")
    if not results:
        print("  No results found.")
        return
    print(f"  Found {len(results)} drug(s):\n")
    for drug in results:
        print(f"  - {drug['name']} [{drug['category']}]")


def cmd_drug_info(db, name):
    drug = db.get_drug(name)
    if not drug:
        print(f"\n  Drug '{name}' not found in database.")
        return
    print_header(f"DRUG INFO: {drug['name']}")
    print(f"  Category:    {drug['category']}")
    print(f"  Condition:   {drug['condition'] or 'N/A'}")
    print(f"  Avg Rating:  {drug['avg_rating'] or 'N/A'}")
    print(f"  Reviews:     {drug['review_count']}")

    effects = db.get_side_effects(drug["id"])
    if effects:
        print(f"\n  Side Effects ({len(effects)}):")
        for se in effects:
            print(f"    - {se['effect_name']} (risk: {se['risk_score']}%)")

    alts = db.get_alternatives(drug["id"])
    if alts:
        print(f"\n  Alternatives ({len(alts)}):")
        for a in alts:
            print(f"    - {a['alternative_name']} (confidence: {a['confidence']:.0f}%)")


def cmd_check_interaction(db, drug_a, drug_b):
    result = db.check_interaction(drug_a, drug_b)
    print_header(f"INTERACTION: {drug_a} + {drug_b}")
    if result:
        print(f"  Risk:   {result.risk}")
        print(f"  Effect: {result.effect}")
    else:
        print("  No known interaction found.")


def cmd_logs(db, log_type):
    if log_type == "recommendation":
        logs = db.get_recommendation_logs()
        print_header("RECOMMENDATION LOGS")
        if not logs:
            print("  No logs yet.")
            return
        for log in logs:
            print(f"  [{log.created_at.strftime('%Y-%m-%d %H:%M')}] "
                  f"{log.input_drug} -> {log.recommended_drug} "
                  f"({log.recommendation_type}, conf: {log.confidence:.0f}%)")
    elif log_type == "interaction":
        logs = db.get_interaction_logs()
        print_header("INTERACTION CHECK LOGS")
        if not logs:
            print("  No logs yet.")
            return
        for log in logs:
            print(f"  [{log.created_at.strftime('%Y-%m-%d %H:%M')}] "
                  f"Drugs: {log.drugs_checked} | Risk: {log.risk_found}")
    else:
        print(f"  Unknown log type '{log_type}'. Use 'recommendation' or 'interaction'.")


def cmd_export(db, table_name):
    valid = ["drugs", "side_effects", "alternatives", "interactions",
             "recommendation_logs", "interaction_logs", "patient_profiles"]
    if table_name not in valid:
        print(f"  Invalid table. Choose from: {', '.join(valid)}")
        return
    df = db.export_to_dataframe(table_name)
    out_path = os.path.join(DATA_DIR, f"export_{table_name}.csv")
    df.to_csv(out_path, index=False)
    print(f"  Exported {len(df)} rows to {out_path}")


def cmd_reset(db):
    print("  Resetting database...")
    db.reset_database()
    print("  Database reset complete. Run 'init' to repopulate.")


def main():
    db = DrugDatabase()

    print("=" * 55)
    print("  MODULE 12 - DATABASE & DRUG STORAGE")
    print("=" * 55)

    commands = {
        "init":     ("Initialize/populate database", lambda: cmd_init(db)),
        "stats":    ("Show database statistics", lambda: cmd_stats(db)),
        "search":   ("Search drugs: search <query>", lambda: cmd_search(db, input("  Search query: ").strip())),
        "info":     ("Drug info: info <name>", lambda: cmd_drug_info(db, input("  Drug name: ").strip())),
        "interact": ("Check interaction: interact <drug1> <drug2>",
                     lambda: cmd_check_interaction(
                         db,
                         input("  Drug 1: ").strip(),
                         input("  Drug 2: ").strip()
                     )),
        "logs":     ("View logs: logs recommendation|interaction",
                     lambda: cmd_logs(db, input("  Log type (recommendation/interaction): ").strip())),
        "export":   ("Export table to CSV: export <table>",
                     lambda: cmd_export(db, input("  Table name: ").strip())),
        "reset":    ("Reset database", lambda: cmd_reset(db)),
        "quit":     ("Exit", lambda: None),
    }

    print("\n  Available commands:")
    for cmd, (desc, _) in commands.items():
        print(f"    {cmd:<10} {desc}")

    while True:
        print()
        inp = input("  module12> ").strip().lower()
        if not inp:
            continue
        if inp == "quit":
            print("  Goodbye!")
            db.close()
            break
        parts = inp.split()
        base = parts[0]
        if base in commands:
            commands[base][1]()
        else:
            print(f"  Unknown command. Available: {', '.join(commands.keys())}")


if __name__ == "__main__":
    main()
