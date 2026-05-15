import os
import re
from cycler import V
from numpy.core.multiarray import empty
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from math import pi
import numpy as np
from collections import OrderedDict, defaultdict
from matplotlib import rcParams
from sklearn.metrics import cohen_kappa_score
from sklearn.utils import resample

def bootstrap_overall_accuracy_ci(
        score_results,
        n_bootstrap=1000,
        random_seed=42):

    """
    Bootstrap 95% CI for macro-averaged overall accuracy.

    OverallAcc =
        mean(course accuracies)

    Resampling is performed independently
    within each curriculum.
    """

    np.random.seed(random_seed)

    ci_results = {}

    for model in model_names:

        bootstrap_scores = []

        # ===== collect per-subject predictions =====
        subject_predictions = {}

        for subject in score_results[ensemble_evaluators[0]]:

            eval_scores_lists = [
                score_results[evaluator][subject].get(model, [])
                for evaluator in ensemble_evaluators
            ]

            if len(eval_scores_lists) == 0:
                continue

            preds = []

            for scores_per_q in zip(*eval_scores_lists):

                scores_per_q = np.array(scores_per_q)

                votes = (scores_per_q == 100).astype(int)

                majority = (
                    np.sum(votes)
                    >= (len(votes) // 2) + 1
                )

                preds.append(1 if majority else 0)

            subject_predictions[subject] = np.array(preds)

        # ===== bootstrap =====
        for _ in range(n_bootstrap):

            course_accs = []

            for subject, preds in subject_predictions.items():

                sampled_preds = resample(
                    preds,
                    replace=True,
                    n_samples=len(preds)
                )

                acc = np.mean(sampled_preds)

                course_accs.append(acc)

            overall_acc = np.mean(course_accs)

            bootstrap_scores.append(overall_acc)

        # ===== original score =====
        original_course_accs = []

        for subject, preds in subject_predictions.items():

            original_course_accs.append(
                np.mean(preds)
            )

        original_acc = np.mean(original_course_accs)

        # ===== CI =====
        ci_low = np.percentile(
            bootstrap_scores,
            2.5
        )

        ci_high = np.percentile(
            bootstrap_scores,
            97.5
        )

        ci_results[model] = {
            "Accuracy": original_acc * 100,
            "CI Lower": ci_low * 100,
            "CI Upper": ci_high * 100
        }

    return ci_results
