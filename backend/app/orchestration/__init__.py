"""Orchestration (owner: M3): runs the intelligence modules and merges their output.

* ``module_registry``  where each of the eight CIOS modules lives and how to load it
* ``analysis_pipeline`` video / script review: content + retention + score
* ``result_aggregator`` one ``AnalysisResult`` from several module outputs
* ``recommendation_orchestrator`` ranked, explained recommendations
"""
