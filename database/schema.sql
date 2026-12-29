-- Люди: язык, любимая кухня и сколько запросов к AI они сделали за день
CREATE TABLE IF NOT EXISTS users (
    id         BIGINT PRIMARY KEY,          -- Telegram ID
    lang       TEXT,
    cuisine    TEXT,
    ai_day     DATE,
    ai_count   INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Названия блюд: номер блюда спрятан в кнопке dish:1000
CREATE TABLE IF NOT EXISTS dishes (
    id   BIGINT GENERATED ALWAYS AS IDENTITY (START WITH 1000) PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);

-- Готовые рецепты от AI, чтобы не спрашивать одно и то же дважды
CREATE TABLE IF NOT EXISTS recipes (
    lang       TEXT NOT NULL,
    dish       TEXT NOT NULL,
    data       JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (lang, dish)
);

-- Что человек уже видел в категории, чтобы не повторяться
CREATE TABLE IF NOT EXISTS shown_dishes (
    user_id  BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category TEXT NOT NULL,
    dish_id  BIGINT NOT NULL REFERENCES dishes(id) ON DELETE CASCADE,
    shown_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, category, dish_id)
);
