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

## Модели (ML engineer)

Обучены три модели на `data/train.csv` (9 143 объекта, 11 признаков), качество измерено на `data/test.csv` (2 286 объектов).

| Модель | Параметры | Accuracy на тесте |
|---|---|---|
| LogisticRegression (baseline) | max_iter=1000 | 77.03% |
| RandomForestClassifier | n_estimators=300 | 85.17% |
| MLPClassifier + StandardScaler | hidden_layer_sizes=(128, 64), max_iter=500 | 84.78% |

Результаты подбора параметров: `data/tuning_results.csv`.
Тестовый набор для оценки моделей (признаки + label): `data/test_data.csv`.

### Файлы моделей (папка `models/`)
- `base.pkl`: baseline
- `nn.pkl`: нейросеть (масштабирование + MLP в одном pipeline)
- `rf.pkl`: Random Forest. Файл слишком большой для GitHub, скачать можно здесь: [(https://drive.google.com/file/d/1RkrDXRe7Ry0V1uT9k2EqoOkx8bHDOOKn/view?usp=sharing)]. Положите его в папку `models/`.

Ноутбук с обучением: `notebooks/` (файл ML engineer).

### Как получить предсказание
```python
import sys; sys.path.append("data")
import joblib
from features import get_features_list, FEATURE_NAMES

model = joblib.load("models/rf.pkl")
x = get_features_list("http://secure-login.example.com/verify", FEATURE_NAMES)
print(model.predict([x]))          # 1 = фишинг, 0 = безопасно
print(model.predict_proba([x]))    # вероятности классов
```
Модели обучены на всех 11 признаках (`FEATURE_NAMES`), а не на `SELECTED_FEATURES`.
