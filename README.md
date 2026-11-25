# Обнаружение фишинговых сайтов по признакам URL

Командный проект по курсу «Основы ИИ в кибербезопасности».
Система получает ссылку и отвечает: **фишинг** или **безопасно**.

Цепочка: датасет → предобработка → модель → оценка → отчёт.

## Структура

```
data/
  raw/phishing_urls_raw.csv   — исходные URL + метки (скачано из открытого источника)
  features.csv                — признаки + label (последний столбец, 1 = фишинг)
  features.py                 — get_features(url): ссылка -> признаки; SELECTED_FEATURES
  train.csv / test.csv        — фиксированное разбиение 80/20 (stratify, random_state=42) для всей команды
  test_urls.csv               — исходные ссылки тестовой выборки (для анализа ошибок / XAI)
  baseline_metrics.csv        — метрики baseline-моделей на test
notebooks/
  01_data_cleaning_eda.ipynb          — загрузка, очистка, признаки, EDA
  02_feature_selection_baseline.ipynb — разбиение, отбор признаков, baseline-модели
  figures/                            — графики (PNG) для отчёта и презентации
docs/
  report_data_section.md      — текст раздела отчёта «Данные и предобработка»
```

## Датасет

Hannousse A., Yahiouche S. *Towards benchmark datasets for machine learning based website phishing detection: An experimental study* (2021).
Лицензия CC BY 4.0. [Статья](https://arxiv.org/abs/2010.12847) · [Mendeley Data](https://data.mendeley.com/datasets/c2gw7fy2j4/3) · на Kaggle — «Web page Phishing Detection Dataset» · [зеркало на Hugging Face](https://huggingface.co/datasets/pirocheto/phishing-url), из которого ноутбук скачивает данные.

Из датасета берём только два столбца: `url` и `status`. Готовые признаки авторов не используем, признаки считаем сами функцией `get_features`.

## Как пользоваться `features.py`

```python
import sys; sys.path.append("data")
from features import get_features, get_features_list, FEATURE_NAMES, SELECTED_FEATURES

get_features("http://secure-login.example.com/verify")                   # dict
model.predict([get_features_list("http://...", SELECTED_FEATURES)])      # список для модели
```

Рекомендуемый набор признаков для моделей — `SELECTED_FEATURES` (10 штук, без `num_suspicious_words`).
Baseline на test: Decision Tree F1 = 0.794, Logistic Regression F1 = 0.746 — основные модели должны быть лучше.

| Признак | Что считает |
|---|---|
| `url_length` | длина URL |
| `domain_length` | длина домена (хоста) |
| `num_dots` | число точек |
| `num_hyphens` | число дефисов |
| `has_at` | есть ли `@` |
| `has_https` | схема https |
| `has_ip` | IP-адрес вместо домена |
| `num_digits` | число цифр |
| `num_slashes` | число `/` |
| `has_suspicious_word` | есть ли login / verify / secure / account / update / bank |
| `num_suspicious_words` | сколько этих слов встретилось |

## Запуск

Локально: `pip install -r requirements.txt`, затем выполнить по порядку `notebooks/01_data_cleaning_eda.ipynb` и `notebooks/02_feature_selection_baseline.ipynb`.

В Google Colab:
```
!git clone <ссылка на этот репозиторий>
%cd <имя репозитория>/notebooks
```
и выполнить ноутбук сверху вниз.
