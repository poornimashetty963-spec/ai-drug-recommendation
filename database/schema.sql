-- ============================================================
-- AI Drug Recommendation System - MySQL Schema
-- Run this script in MySQL Workbench to create the database
-- ============================================================

CREATE DATABASE IF NOT EXISTS drug_recommendation
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE drug_recommendation;

-- -----------------------------------------------------------
-- 1. Drugs
-- -----------------------------------------------------------
DROP TABLE IF EXISTS drugs;
CREATE TABLE drugs (
  id          INT           NOT NULL AUTO_INCREMENT,
  name        VARCHAR(200)  NOT NULL,
  name_lower  VARCHAR(200)  NOT NULL,
  category    VARCHAR(100)  DEFAULT 'Unknown',
  `condition` TEXT,
  uses        TEXT,
  avg_rating  FLOAT         DEFAULT 0.0,
  review_count INT          DEFAULT 0,
  created_at  DATETIME      DEFAULT CURRENT_TIMESTAMP,

  PRIMARY KEY (id),
  INDEX idx_drug_name (name),
  INDEX idx_drug_name_lower (name_lower),
  UNIQUE KEY uq_drug_name (name_lower)
) ENGINE=InnoDB;

-- -----------------------------------------------------------
-- 2. Side Effects
-- -----------------------------------------------------------
DROP TABLE IF EXISTS side_effects;
CREATE TABLE side_effects (
  id           INT           NOT NULL AUTO_INCREMENT,
  drug_id      INT           NOT NULL,
  effect_name  VARCHAR(200)  NOT NULL,
  risk_score   FLOAT         DEFAULT 0.0,
  source       VARCHAR(50)   DEFAULT 'knowledge_base',

  PRIMARY KEY (id),
  INDEX idx_se_drug_id (drug_id),
  CONSTRAINT fk_se_drug FOREIGN KEY (drug_id)
    REFERENCES drugs(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- -----------------------------------------------------------
-- 3. Alternatives
-- -----------------------------------------------------------
DROP TABLE IF EXISTS alternatives;
CREATE TABLE alternatives (
  id                INT           NOT NULL AUTO_INCREMENT,
  drug_id           INT           NOT NULL,
  alternative_name  VARCHAR(200)  NOT NULL,
  confidence        FLOAT         DEFAULT 0.0,

  PRIMARY KEY (id),
  INDEX idx_alt_drug_id (drug_id),
  UNIQUE KEY uq_alternative (drug_id, alternative_name),
  CONSTRAINT fk_alt_drug FOREIGN KEY (drug_id)
    REFERENCES drugs(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- -----------------------------------------------------------
-- 4. Interactions
-- -----------------------------------------------------------
DROP TABLE IF EXISTS interactions;
CREATE TABLE interactions (
  id          INT           NOT NULL AUTO_INCREMENT,
  drug_a      VARCHAR(200)  NOT NULL,
  drug_b      VARCHAR(200)  NOT NULL,
  risk        VARCHAR(20)   DEFAULT 'Moderate',
  effect      TEXT,
  created_at  DATETIME      DEFAULT CURRENT_TIMESTAMP,

  PRIMARY KEY (id),
  INDEX idx_int_drug_a (drug_a),
  INDEX idx_int_drug_b (drug_b),
  UNIQUE KEY uq_interaction (drug_a, drug_b)
) ENGINE=InnoDB;

-- -----------------------------------------------------------
-- 5. Recommendation Logs
-- -----------------------------------------------------------
DROP TABLE IF EXISTS recommendation_logs;
CREATE TABLE recommendation_logs (
  id                    INT           NOT NULL AUTO_INCREMENT,
  input_drug            VARCHAR(200)  NOT NULL,
  recommended_drug      VARCHAR(200)  NOT NULL,
  recommendation_type   VARCHAR(50)   DEFAULT 'alternative',
  confidence            FLOAT         DEFAULT 0.0,
  patient_age           INT           DEFAULT NULL,
  patient_condition     TEXT,
  patient_allergy       TEXT,
  created_at            DATETIME      DEFAULT CURRENT_TIMESTAMP,

  PRIMARY KEY (id),
  INDEX idx_rec_input (input_drug),
  INDEX idx_rec_created (created_at)
) ENGINE=InnoDB;

-- -----------------------------------------------------------
-- 6. Interaction Logs
-- -----------------------------------------------------------
DROP TABLE IF EXISTS interaction_logs;
CREATE TABLE interaction_logs (
  id            INT           NOT NULL AUTO_INCREMENT,
  drugs_checked TEXT          NOT NULL,
  risk_found    VARCHAR(20)   DEFAULT 'None',
  details       TEXT,
  created_at    DATETIME      DEFAULT CURRENT_TIMESTAMP,

  PRIMARY KEY (id),
  INDEX idx_int_log_created (created_at)
) ENGINE=InnoDB;

-- -----------------------------------------------------------
-- 7. Patient Profiles
-- -----------------------------------------------------------
DROP TABLE IF EXISTS patient_profiles;
CREATE TABLE patient_profiles (
  id            INT           NOT NULL AUTO_INCREMENT,
  name          VARCHAR(200)  DEFAULT 'Anonymous',
  age           INT           DEFAULT NULL,
  gender        VARCHAR(20)   DEFAULT '',
  weight        FLOAT         DEFAULT NULL,
  blood_group   VARCHAR(10)   DEFAULT '',
  allergies     TEXT,
  conditions    TEXT,
  medications   TEXT,
  created_at    DATETIME      DEFAULT CURRENT_TIMESTAMP,
  updated_at    DATETIME      DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

  PRIMARY KEY (id)
) ENGINE=InnoDB;
