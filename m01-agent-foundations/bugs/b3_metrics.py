"""BUG 3. The dashboard says precision went UP when we lowered the threshold and sent reps more junk."""


def precision_recall(pred, labels):
    """pred and labels: {id: 'yes'|'no'}. Returns (precision, recall)."""
    tp = sum(pred[i] == "yes" and labels[i] == "yes" for i in pred)
    fp = sum(pred[i] == "yes" and labels[i] == "no" for i in pred)
    fn = sum(pred[i] == "no" and labels[i] == "yes" for i in pred)
    precision = tp / (tp + fn) if tp + fn else 0.0
    recall = tp / (tp + fp) if tp + fp else 0.0
    return precision, recall
