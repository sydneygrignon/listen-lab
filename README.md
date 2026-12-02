# listenlab

a local dashboard for exploring your spotify listening history. see your top artists and tracks, compare listening across years, and follow a favorite song over time.

![the listenlab dashboard using fictional listening data](dashboard.png)

## try it

from the project directory, with python 3.13:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run listenlab.py
```

open [localhost:8501](http://127.0.0.1:8501). the app starts with fictional listening history, so you can try it without a spotify account or api key.

## use your own history

request **extended streaming history** in [spotify’s privacy settings](https://www.spotify.com/account/privacy/). unzip it, then choose **my spotify export** and select the audio json files. listenlab counts minutes played for music tracks and groups dates in utc. [spotify’s export guide](https://support.spotify.com/ca-en/article/understanding-your-data/)

the app binds to localhost and processes imports in memory. keep personal exports out of git and use them only with a copy you run locally.

## tests

```sh
python -m unittest discover -s tests
```

[mit license](LICENSE).
