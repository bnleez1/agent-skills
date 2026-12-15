# Google Apps Script & ParloCue Reference

## Key Google Apps Script Patterns

### 1. Required Form Settings
```javascript
form.setIsQuiz(true)
    .setCollectEmail(true)
    .setLimitOneResponsePerUser(true)
    .setProgressBar(true)
    .setAllowResponseEdits(false)
    .setAcceptingResponses(false);
```

### 2. Fisher-Yates Shuffling (Questions per Lecture & Options per Item)
```javascript
function shuffleArray(array) {
  for (var i = array.length - 1; i > 0; i--) {
    var j = Math.floor(Math.random() * (i + 1));
    var temp = array[i];
    array[i] = array[j];
    array[j] = temp;
  }
  return array;
}
```
Inside the lecture loop:
- `var shuffledQuestions = shuffleArray(lecture.questions.slice());`
- `var shuffledOptions = shuffleArray(qData.options.slice());`

### 3. Time-Driven Triggers
- Use explicit UTC offsets in `OPEN_TIMESTAMP` and `CLOSE_TIMESTAMP` based on the course time zone and each date.
- Wrap `ScriptApp.newTrigger(fnName).timeBased().at(targetDate).create()` in a retry helper (`createTimeTriggerWithRetry_`) with `Utilities.sleep(1500)` between calls to avoid transient Apps Script trigger-creation errors.
- Always include `manualOpenQuizNow()`, `manualCloseQuizNow()`, `printFormUrls()`, and `buildTOEFLQuiz_Fast()` (skips per-item feedback if Forms API is slow).

## ParloCue JSON Schema (`version: 1`)

```json
{
    "defaultPauseMs": 600,
    "lines": [
        {
            "hasPitchOverride": false,
            "hasRateOverride": false,
            "id": "l1",
            "pauseMs": 5000,
            "pitchOverride": 0,
            "rateOverride": 0,
            "speakerId": "s1",
            "text": "Lecture 1: Title"
        },
        {
            "hasPitchOverride": false,
            "hasRateOverride": false,
            "id": "l2",
            "pauseMs": 600,
            "pitchOverride": 0,
            "rateOverride": 0,
            "speakerId": "s1",
            "text": "First paragraph of the lecture..."
        }
    ],
    "speakers": [
        {
            "color": "#4ECDC4",
            "defaultPauseMs": 600,
            "id": "s1",
            "name": "Lecture 1 (Thomas)",
            "pitch": 0,
            "rate": 0,
            "voice": "en-GB-ThomasNeural"
        },
        {
            "autoPool": true,
            "color": "#FFD60A",
            "defaultPauseMs": 600,
            "id": "s6",
            "name": "Natasha",
            "pitch": 0,
            "rate": 0,
            "voice": "en-AU-NatashaNeural"
        }
    ],
    "title": "Project_Title",
    "version": 1
}
```

> Always include `N + 10` total speakers in `"speakers"`: the `N` active speakers referenced by `"lines"` plus 10 additional distinct randomized English voices marked with `"autoPool": true`.
