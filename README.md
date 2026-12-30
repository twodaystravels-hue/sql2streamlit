# _demo

## Try it on sample data

    pip install -r requirements.txt
    SAGA_APP_DEMO=1 streamlit run streamlit_app.py

In PowerShell, run `$env:SAGA_APP_DEMO=1` first, then the streamlit line on its own.

## Run it on live data

Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, fill it in, and run
`streamlit run streamlit_app.py`. A failed query shows an error, never sample figures.

## Change it

- Data and settings: the data is in `queries/rows.sql`, the words and measures in `settings.py`.
- `python test_app.py`: checks the sums and tries every main control
