import os
import re
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from collections import defaultdict, OrderedDict
from matplotlib import rcParams

def evaluate_single_evaluator_vs_gt(
        score_results,
        gt_binary,
        n_bootstrap=1000,
        random_seed=42):

    import numpy as np
    import pandas as pd

    np.random.seed(random_seed)

    evaluator_metrics = {}

    for evaluator in ensemble_evaluators:

        all_gt = []
        all_ev = []

        # ==================================================
        # Aggregate all subjects/models
        # ==================================================
        for subject in gt_binary:

            for model in model_names:

                gt_list = gt_binary[subject][model]

                ev_list = score_results[
                    evaluator
                ][subject][model]

                for g, e in zip(gt_list, ev_list):

                    all_gt.append(g)
                    all_ev.append(e)

        gt = np.array(all_gt)
        ev = np.array(all_ev)

        # ==================================================
        # Original Agreement
        # ==================================================
        agree = np.mean(gt == ev)

        # ==================================================
        # Original Kappa
        # ==================================================
        p_o = agree

        p_yes_gt = np.mean(gt)
        p_yes_ev = np.mean(ev)

        p_e = (
            p_yes_gt * p_yes_ev
            + (1 - p_yes_gt)
            * (1 - p_yes_ev)
        )

        kappa = (
            p_o - p_e
        ) / (
            1 - p_e + 1e-8
        )

        # ==================================================
        # Bootstrap CI
        # ==================================================
        agreement_scores = []
        kappa_scores = []

        n = len(gt)

        for _ in range(n_bootstrap):

            idx = np.random.choice(
                n,
                n,
                replace=True
            )

            gt_sample = gt[idx]
            ev_sample = ev[idx]

            # ===== Agreement =====
            boot_agree = np.mean(
                gt_sample == ev_sample
            )

            # ===== Kappa =====
            p_o_boot = boot_agree

            p_yes_gt_boot = np.mean(
                gt_sample
            )

            p_yes_ev_boot = np.mean(
                ev_sample
            )

            p_e_boot = (
                p_yes_gt_boot
                * p_yes_ev_boot
                + (1 - p_yes_gt_boot)
                * (1 - p_yes_ev_boot)
            )

            boot_kappa = (
                p_o_boot - p_e_boot
            ) / (
                1 - p_e_boot + 1e-8
            )

            agreement_scores.append(
                boot_agree
            )

            kappa_scores.append(
                boot_kappa
            )

        # ==================================================
        # CI
        # ==================================================
        agreement_ci_lower = np.percentile(
            agreement_scores,
            2.5
        )

        agreement_ci_upper = np.percentile(
            agreement_scores,
            97.5
        )

        kappa_ci_lower = np.percentile(
            kappa_scores,
            2.5
        )

        kappa_ci_upper = np.percentile(
            kappa_scores,
            97.5
        )

        # ==================================================
        # Pretty Name
        # ==================================================
        plot_evaluator = evaluator

        if "qwen-plus-2025-04-28" in plot_evaluator:
            plot_evaluator = "qwen-plus"

        # ==================================================
        # Save
        # ==================================================
        evaluator_metrics[plot_evaluator] = {

            "Agreement Rate":
                round(agree, 4),

            "Agreement CI Lower":
                round(agreement_ci_lower, 4),

            "Agreement CI Upper":
                round(agreement_ci_upper, 4),

            "Kappa Coefficient":
                round(kappa, 4),

            "Kappa CI Lower":
                round(kappa_ci_lower, 4),

            "Kappa CI Upper":
                round(kappa_ci_upper, 4)
        }

    # ======================================================
    # DataFrame
    # ======================================================
    df = pd.DataFrame(
        evaluator_metrics
    ).T

    df = df.sort_values(
        by="Agreement Rate",
        ascending=False
    )

    return df
    