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

def run_mcnemar_tests(model_binary_results):

    import pandas as pd
    import numpy as np
    from statsmodels.stats.contingency_tables import mcnemar

    comparisons = [

        ("qwen3.5-plus", "deepseek-v3.2"),
        ("qwen3.5-plus", "kimi-k2.5"),
        ("deepseek-v3.2", "kimi-k2.5")
    ]

    results = []

    for model_a, model_b in comparisons:

        a = model_binary_results[model_a]
        b = model_binary_results[model_b]

        # ======================================
        # contingency table
        # ======================================

        both_correct = np.sum((a == 1) & (b == 1))

        a_correct_b_wrong = np.sum(
            (a == 1) & (b == 0)
        )

        a_wrong_b_correct = np.sum(
            (a == 0) & (b == 1)
        )

        both_wrong = np.sum(
            (a == 0) & (b == 0)
        )

        table = [

            [both_correct, a_correct_b_wrong],

            [a_wrong_b_correct, both_wrong]
        ]

        # ======================================
        # McNemar Test
        # ======================================

        discordant = (
            a_correct_b_wrong +
            a_wrong_b_correct
        )

        # avoid divide-by-zero
        if discordant == 0:

            statistic = 0.0
            pvalue = 1.0

        else:

            result = mcnemar(
                table,
                exact=False,
                correction=True
            )

            statistic = float(result.statistic)
            pvalue = float(result.pvalue)

        results.append({

            "Model A": model_a,
            "Model B": model_b,

            "A Correct / B Wrong":
                int(a_correct_b_wrong),

            "A Wrong / B Correct":
                int(a_wrong_b_correct),

            "McNemar Statistic":
                round(statistic, 4),

            "p-value":
                round(pvalue, 6),

            "Significant (p < 0.05)":
                pvalue < 0.05
        })

    return pd.DataFrame(results)
