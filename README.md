# Meta-analysis on Traversability in Off-road Environments (Aerial vs. Ground View)

## Project Objective

This repository supports the quantitative meta-analysis accompanying the manuscript *Meta-analysis on Traversability in Off-road Environments: aerial view versus ground view* (submitted to *Robotics and Autonomous Systems*). Its primary goal is to organize, standardize, and analyze published studies on off-road traversability assessment in order to compare aerial and ground perspectives, examine relationships among modeling approaches (such as appearance, geometry, proprioceptive, and terrain-based representations), and clarify how these methods align across different environmental contexts.

## Repository Contents

- **`Gráficas Arts TTA.xlsx`**: Structured spreadsheet workbook containing the curated study corpus, manual annotations, binarized indicator matrices, summary counts, and comparative visual sheets used to consolidate metadata across aerial and ground viewpoints.
- **`17.Metanalisis.ipynb`**: Jupyter Notebook implementing the reproducible statistical workflow for exploring co-occurrence patterns, computing signed pairwise association metrics ($\phi$ via correlation matrices), evaluating contingency relationships ($\chi^2$ and exact tests), and generating summary figures for the manuscript.

## Methodology and Workflow

1. **Data Compilation and Curation (`Gráficas Arts TTA.xlsx`)**: Studies are gathered in a central ledger and mapped to consistent categorical attributes covering viewpoint (`Perspectiva`: ground vs. aerial), traversability modeling paradigms, and environmental categories. Dedicated sheets support cross-checking totals, deriving binary indicators, and preparing comparative charts.
2. **Harmonization and Matrix Construction (`17.Metanalisis.ipynb`)**: The binarized dataset is loaded into Python and segmented into global, aerial, and ground subsets so that pairwise relationships can be inspected both overall and stratified by viewpoint.
3. **Directional Association Analysis**: Pairwise correlation and covariance matrices preserve the direction of association between binary indicators, allowing researchers to distinguish positive co-occurrence from negative or mutually exclusive patterns.
4. **Contingency and Subgroup Exploration**: Cross-tabulations and hypothesis tests ($\chi^2$ and Fisher-style exact checks where appropriate) complement the correlation views to highlight statistically noteworthy pairings and support the tables and figures reported in the article.