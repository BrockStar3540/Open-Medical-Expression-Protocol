from omep_dictionary import translate, verify

request = {"source": "en", "target": "es", "items": [{"id": "a", "text": "headache"}]}
answer = translate(request)
if answer["status"] == "hold":
    print("Review the original", answer["reason"])
else:
    for line in answer["lines"]:
        print(line["translation"])
        print(line["englishControl"]["definition"])
    print(verify(request, [{"id": "a", "text": "dolor de cabeza"}])["status"])
