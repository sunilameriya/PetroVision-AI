CREATE DATABASE IF NOT EXISTS petrovision_ai;
USE petrovision_ai;

CREATE TABLE IF NOT EXISTS oil_prices (
    date DATE PRIMARY KEY,
    brent_usd_per_barrel DECIMAL(12,4) NULL,
    wti_usd_per_barrel DECIMAL(12,4) NULL,
    brent_minus_wti_usd DECIMAL(12,4) NULL
);

CREATE TABLE IF NOT EXISTS oil_market_features (
    date DATE PRIMARY KEY,
    brent_usd_per_barrel DECIMAL(12,4) NULL,
    wti_usd_per_barrel DECIMAL(12,4) NULL,
    brent_minus_wti_usd DECIMAL(12,4) NULL,
    brent_return_1d DOUBLE NULL,
    brent_return_5d DOUBLE NULL,
    brent_ma_5 DOUBLE NULL,
    brent_ma_20 DOUBLE NULL,
    brent_volatility_20d DOUBLE NULL,
    wti_return_1d DOUBLE NULL,
    wti_return_5d DOUBLE NULL,
    wti_ma_5 DOUBLE NULL,
    wti_ma_20 DOUBLE NULL,
    wti_volatility_20d DOUBLE NULL,
    brent_shock_threshold DOUBLE NULL,
    brent_price_shock TINYINT NULL,
    next_trading_day_brent_return DOUBLE NULL,
    next_day_up TINYINT NULL
);

CREATE TABLE IF NOT EXISTS model_predictions (
    prediction_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    prediction_date DATE NOT NULL,
    target_date DATE NOT NULL,
    model_name VARCHAR(100) NOT NULL,
    predicted_direction TINYINT NOT NULL,
    probability_up DECIMAL(8,6) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_model_target (target_date, model_name)
);

CREATE TABLE IF NOT EXISTS price_shocks (
    shock_date DATE PRIMARY KEY,
    benchmark VARCHAR(20) NOT NULL,
    price_usd_per_barrel DECIMAL(12,4) NULL,
    daily_return DOUBLE NULL,
    trailing_threshold DOUBLE NULL,
    detection_method VARCHAR(100) NOT NULL
);
