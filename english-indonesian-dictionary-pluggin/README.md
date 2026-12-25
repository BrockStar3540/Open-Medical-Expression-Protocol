# OMEP English/Indonesian Plugin

This adapter uses the teaching vocabulary. The full reference library is English only. Keep the English control visible and have a person check the result. No medical decisions or automatic translation.

From the extracted project root, run either example.

~~~sh
python3 -c "import runpy; adapter = runpy.run_path('english-indonesian-dictionary-pluggin/plugin.py'); render = adapter['from_english']; print(render('headache'))"
node --input-type=module -e "import {fromEnglish} from './english-indonesian-dictionary-pluggin/index.mjs'; console.log(fromEnglish('headache'))"
~~~

Run locally with Python 3.11+ or Node.js 20+. The adapter and teaching code are distributed under the MIT license.
