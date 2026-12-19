from roombrain import gen_corpus, validate, score
msgs, truth = gen_corpus(50000)
assert len(msgs) == 50000
fake = {"decisions":[{"claim":"x","cite":[1234,23456,45678]}],
        "contradictions":[{"claim":"y","cite":[3456,34567]}],
        "open_tasks":[{"claim":"z","cite":[9876,43210]}]}
assert validate(fake, msgs) == []
assert score(fake, truth) == {"decisions":"3/3","contradictions":"2/2","tasks":"2/2"}
assert validate({"decisions":[{"claim":"bad","cite":[999999]}]}, msgs)
print("offline tests OK: corpus, citation validator, planted-truth scorer")
