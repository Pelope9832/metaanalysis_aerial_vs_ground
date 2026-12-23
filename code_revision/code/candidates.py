"""Candidatos terrestres: muestra aleatoria de OpenAlex (semilla 61226), criba por titulo y codificacion provisional por abstract.
Uso: python3 -I src/candidates.py <out_dir>
Marco A: title.search 'traversability AND terrain', 2016-2025 (238 registros; muestra 70).
Marco B: title.search 'traversability AND off-road', 2016-2025 (57 registros; muestra 17).
decision: I = incluido; X = excluido (motivo); Y = ya esta en los 63; A = aereo o satelital (no terrestre).
"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import pandas as pd, numpy as np
from scipy import stats
import stats_util as su

out = sys.argv[1]
# (marco, titulo, anio, tipo, doi, decision, motivo)
S = [
 ("A", "Learning Off-Road Terrain Traversability With Self-Supervisions Only", 2023, "article", "10.1109/lra.2023.3284356", "I", ""),
 ("A", "Variable stiffness locomotion with guaranteed stability for quadruped robots traversing uneven terrains", 2022, "article", "10.3389/frobt.2022.874290", "X", "control de locomoción"),
 ("A", "A Semi-Autonomous Unstructured Terrain Traversal System Based on Arm-Flipper Compound Control for Multi-Flipper and Multi-Arm Disaster Response Robots", 2018, "conference-paper", "10.1299/jsmermd.2018.2a1-d12", "X", "control de locomoción"),
 ("A", "Hybrid Trajectory Optimization for Autonomous Terrain Traversal of Articulated Tracked Robots", 2023, "article", "10.1109/lra.2023.3337593", "X", "optimización de trayectoria sin cálculo de transitabilidad (visto el abstract)"),
 ("A", "Towards Safer Planetary Exploration: A Hybrid Architecture for Terrain Traversability Analysis in Mars Rovers", 2024, "conference-paper", "10.52202/078357-0158", "I", ""),
 ("A", "TCRRT: A Novel Path Planning Approach of Field Robots for Optimizing the Traversal Cost in Diversified Terrains", 2025, "article", "10.1002/tee.70034", "I", ""),
 ("A", "Terrain Traversability Mapping Based on LiDAR and Camera Fusion", 2022, "conference-paper", "10.1109/icara55094.2022.9738526", "I", ""),
 ("A", "6 Wheeled Mars rover design for terrain traversing, equipment servicing, astronaut assistance and on-board testing", 2016, "conference-paper", "10.1109/sii.2016.7844117", "X", "diseño de vehículo"),
 ("A", "Uav-Ugv Measurement-Driven Collaborative Navigation for Terrain Traversability and Obstacle Detection Using Gradient Boosting and Image Processing", 2024, "preprint", "10.2139/ssrn.5028074", "A", "vista aérea (UAV-UGV)"),
 ("A", "Navigation on the Line: Traversability Analysis and Path Planning for Extreme-Terrain Rappelling Rovers", 2020, "conference-paper", "10.1109/iros45743.2020.9341409", "I", ""),
 ("A", "Modelling optimisation of vehicle velocity for wheeled construction vehicles traversing in off-road terrain", 2018, "article", "10.1504/ijvp.2018.095297", "I", "dudoso: ensayo terramecánico"),
 ("A", "Risk-aware Path Planning via Probabilistic Fusion of Traversability Prediction for Planetary Rovers on Heterogeneous Terrains", 2023, "conference-paper", "10.1109/icra48891.2023.10161466", "I", ""),
 ("A", "On terrain traversability analysis in unstructured environments: recent advances in forest applications", 2025, "review", "10.1007/s11370-025-00591-4", "X", "revisión (EC2)"),
 ("A", "On Unsupervised Learning of Traversal Cost and Terrain Types Identification Using Self-organizing Maps", 2019, "conference-paper", "10.1007/978-3-030-30487-4_50", "I", ""),
 ("A", "Traversing The Terrain of Indigenous Land-Based Education", 2017, "book-chapter", "10.1515/9780887555176-007", "X", "otro campo"),
 ("A", "State estimation and traversability map construction method of a quadruped robot on soft uneven terrain", 2023, "article", "10.1002/rob.22175", "I", ""),
 ("A", "Real-Time Terrain Traversability Analysis and Mapping for Autonomous Robotics in Dynamic Environments: Fusing Appearance- and Geometry-Based Approaches", 2025, "article", "10.1002/rob.70097", "I", ""),
 ("A", "Body-terrain interaction affects large bump traversal of insects and legged robots", 2018, "article", "10.1088/1748-3190/aaa2d0", "X", "biomecánica"),
 ("A", "Adaptive locomotion control of hexapod walking robot for traversing rough terrains with position feedback only", 2019, "article", "10.1016/j.robot.2019.03.008", "X", "control de locomoción"),
 ("A", "Traversability analysis with vision and terrain probing for safe legged robot navigation", 2022, "article", "10.3389/frobt.2022.887910", "I", ""),
 ("A", "Thinking Race: Traversing Perilous Terrain with Bernadine Han", 2025, "article", "10.1080/10481885.2025.2574572", "X", "otro campo"),
 ("A", "Learning to traverse challenging terrain using BGRU-Attention", 2023, "conference-paper", "10.1109/robio58561.2023.10354828", "X", "control de locomoción"),
 ("A", "Kinematics-Based Simulation and Animation of Articulated Rovers Traversing Uneven Terrains", 2019, "article", "10.1017/s0263574718001431", "X", "simulación cinemática"),
 ("A", "PIETRA: Physics-Informed Evidential Learning for Traversing Out-of-Distribution Terrain", 2025, "article", "10.1109/lra.2025.3527285", "I", ""),
 ("A", "Classifying Agricultural Terrain for Machinery Traversability Purposes", 2016, "article", "10.1016/j.ifacol.2016.10.083", "I", ""),
 ("A", "Traversing the Terrain: Potential Pitfalls within the AJCC 8th Edition Staging System for Lip and Oral Cavity Cancers", 2024, "article", "10.1007/s12105-024-01663-0", "X", "otro campo"),
 ("A", "Spherical planetary robot for rugged terrain traversal", 2017, "conference-paper", "10.1109/aero.2017.7943758", "X", "diseño de vehículo"),
 ("A", "Traversing Terrain and Staying Put: Performing Endurance", 2022, "book-chapter", "", "X", "otro campo"),
 ("A", "Learning multiobjective rough terrain traversability", 2022, "article", "10.1016/j.jterra.2022.04.002", "Y", "Wallin 2022"),
 ("A", "Actively Articulated Wheel-on-Limb Mobility for Traversing Europa Analogue Terrain", 2021, "book-chapter", "10.1007/978-981-15-9460-1_24", "X", "diseño de vehículo"),
 ("A", "Multi-terrain traversability of mobile robots using deep learning", 2020, "report", "", "X", "informe sin DOI ni texto accesible"),
 ("A", "Snakes combine vertical and lateral bending to traverse uneven terrain", 2022, "article", "10.1088/1748-3190/ac59c5", "X", "biomecánica"),
 ("A", "Simulation of snakes using vertical body bending to traverse terrain with large height variation", 2022, "preprint", "10.48550/arxiv.2207.13141", "X", "biomecánica"),
 ("A", "A Study of Compliance for Sub-crawler Rotating Shaft of Terrain Adaptive Crawler Robot in Traversing Rough Terrain", 2017, "conference-paper", "10.1299/jsmermd.2017.1p2-o01", "X", "diseño de vehículo"),
 ("A", "Traversées. L'histoire de l'art du Québec au musée et à l'université, un terrain partagé", 2018, "article", "10.7202/1052634ar", "X", "otro campo"),
 ("A", "Learning When to Switch: Composing Controllers to Traverse a Sequence of Terrain Artifacts", 2021, "conference-paper", "10.1109/iros51168.2021.9636233", "X", "control de locomoción"),
 ("A", "How snakes traverse large obstacles in complex 3-D terrain", 2021, "conference-abstract", "", "X", "biomecánica"),
 ("A", "Traversability-based RRT for Mobile Robot Path Planning in Rough Terrain", 2017, "conference-paper", "10.1299/jsmekanto.2017.23.817", "I", ""),
 ("A", "Analysis of Resistance Reduction via Support Vector Regression and Experiment on a Submerged Floating Vehicle Fitted with an Air Curtain Traversing Deep Soft Terrains", 2025, "article", "10.52710/mt.192", "X", "vehículo sumergido"),
 ("A", "Blade-type crawler vehicle with gyro wheel for stably traversing uneven terrain at high speed", 2017, "conference-paper", "10.1109/icra.2017.7989555", "X", "diseño de vehículo"),
 ("A", "STAF: Interaction-Based Design and Evaluation of Sensorized Terrain-Adaptive Foot for Legged Robot Traversing on Soft Slopes", 2024, "article", "10.1109/tmech.2024.3350183", "X", "diseño de vehículo"),
 ("A", "TNS: Terrain Traversability Mapping and Navigation System for Autonomous Excavators", 2022, "conference-paper", "10.15607/rss.2022.xviii.049", "Y", "Guan 2022"),
 ("A", "A reliable traversability learning method based on human-demonstrated risk cost mapping for mobile robots over uneven terrain", 2024, "article", "10.1016/j.engappai.2024.109339", "I", ""),
 ("A", "Energy-Based Legged Robots Terrain Traversability Modeling via Deep Inverse Reinforcement Learning", 2022, "article", "10.1109/lra.2022.3188100", "I", ""),
 ("A", "Analysis of Vibration Characteristic for Flexible Mono-tread Mobile Track (FMT) Traversing on Rough Terrain", 2019, "conference-paper", "10.1299/jsmermd.2019.2p2-q02", "X", "diseño de vehículo"),
 ("A", "Overview of Terrain Traversability Evaluation for Autonomous Robots", 2024, "article", "10.1002/rob.22461", "X", "revisión (EC2)"),
 ("A", "Prediction of Vibrations as a Measure of Terrain Traversability in Outdoor Structured and Natural Environments", 2016, "conference-paper", "10.1007/978-3-319-29451-3_23", "I", ""),
 ("A", "Learning risk-mediated traversability maps in unstructured terrains navigation through robot-oriented models", 2021, "article", "10.1016/j.ins.2021.06.007", "I", ""),
 ("A", "Learning to traverse challenging terrain using vision and forward kinematics", 2025, "conference-paper", "10.1109/iros60139.2025.11247649", "X", "control de locomoción"),
 ("A", "An Improved Theta* Algorithm Based on Terrain Directional Traversability", 2016, "article", "10.11728/cjss2016.03.401", "I", ""),
 ("A", "Traversing the terrain of higher education: experiences of refugee youth on the inside", 2019, "article", "10.1080/13603116.2019.1707302", "X", "otro campo"),
 ("A", "Proprioception and Tail Control Enable Extreme Terrain Traversal by Quadruped Robots", 2023, "conference-paper", "10.1109/iros55552.2023.10342384", "X", "control de locomoción"),
 ("A", "Aerial Reconnaissance and Ground Robot Terrain Learning in Traversal Cost Assessment", 2020, "conference-paper", "10.1007/978-3-030-43890-6_1", "A", "vista aérea (reconocimiento aéreo)"),
 ("A", "Adaptive Terrain Traversability Prediction based on Multi-Source Transfer Gaussian Processes", 2021, "conference-paper", "10.1109/iros51168.2021.9636528", "I", ""),
 ("A", "Traversing the Language and Literacy Terrain: An Ethnographic Study of Indonesian Cross-Cultural Children's Experiences in a U.S. Context", 2025, "article", "10.1080/19388071.2025.2579318", "X", "otro campo"),
 ("A", "Semantic Terrain Traversability Analysis Based on Deep Learning Aimed at Planetary Rover Navigation", 2024, "article", "10.1007/s42496-024-00238-0", "I", ""),
 ("A", "Terrain traversability prediction through self-supervised learning and unsupervised domain adaptation on synthetic data", 2024, "article", "10.1007/s10514-024-10158-4", "I", ""),
 ("A", "Terrain-Shape-Adaptive Coverage Path Planning With Traversability Analysis", 2024, "article", "10.1007/s10846-024-02073-8", "Y", "Qiu 2024"),
 ("A", "Stereo-based terrain traversability analysis using normal-based segmentation and superpixel surface analysis", 2019, "preprint", "10.48550/arxiv.1907.06823", "I", ""),
 ("A", "Engineered T cells traverse new terrain", 2025, "article", "10.1038/d41573-025-00002-4", "X", "otro campo"),
 ("A", "Tsun: A Traversability-Based Safety-Ensured Uneven Terrain Navigation System", 2024, "preprint", "10.2139/ssrn.4941923", "I", ""),
 ("A", "Contrastive Label Disambiguation for Self-Supervised Terrain Traversability Learning in Off-Road Environments", 2025, "article", "10.1109/tits.2025.3611408", "Y", "Xue 2023 (versión publicada)"),
 ("A", "Terrain Learning Using Time Series of Ground Unit Traversal Cost", 2020, "conference-paper", "10.1007/978-3-030-43890-6_8", "I", ""),
 ("A", "Youthful Bodies as Mnemonic Artifacts: Traversing the Cultural Terrain from Traditional to Popular Dances in Post-independent Ghana", 2021, "book-chapter", "10.1007/978-3-030-71083-5_8", "X", "otro campo"),
 ("A", "Multi-Robot Traversal of 3D Terrain Using Adversarial Reinforcement Learning", 2025, "article", "10.55041/ijsrem44404", "X", "control de locomoción"),
 ("A", "Towards Zero-Shot Terrain Traversability Estimation: Challenges and Opportunities", 2025, "preprint", "10.48550/arxiv.2508.01715", "I", "dudoso: artículo de posición"),
 ("A", "Humanoid navigation in uneven terrain using learned estimates of traversability", 2017, "conference-paper", "10.1109/humanoids.2017.8239531", "I", ""),
 ("A", "A practical quantification of longitudinal slippage of robot platform wheels traversing on solid balls based uneven terrain", 2021, "article", "10.1016/j.jterra.2021.11.003", "I", "dudoso: ensayo terramecánico"),
 ("A", "Terrain classification-based rover traverse planner with kinematic constraints for Mars exploration", 2021, "article", "10.1016/j.pss.2021.105371", "I", ""),
 ("A", "An Adaptive Genetic Algorithm Based Neural Network for Traversability Analysis Under Uncertain Terrain Conditions", 2018, "book-chapter", "10.1007/978-981-10-6890-4_10", "I", ""),
 ("B", "Learning Off-Road Terrain Traversability With Self-Supervisions Only", 2023, "article", "10.1109/lra.2023.3284356", "D", "duplicado del marco A"),
 ("B", "Moving Off-Road: Traversing Taskscapes at Wari Camp, Belize", 2019, "article", "", "X", "otro campo"),
 ("B", "RoadRunner—Learning Traversability Estimation for Autonomous Off-Road Driving", 2024, "article", "10.1109/tfr.2024.3464369", "I", ""),
 ("B", "Modelling optimisation of vehicle velocity for wheeled construction vehicles traversing in off-road terrain", 2018, "article", "10.1504/ijvp.2018.095297", "D", "duplicado del marco A"),
 ("B", "Traversability analysis for off-road environments using locomotion experiments and earth observation data", 2023, "article", "10.1016/j.robot.2023.104494", "A", "datos de observación de la Tierra (satélite)"),
 ("B", "IRisPath: Enhancing Costmap for Off-Road Navigation with Robust IR-RGB Fusion for Improved Day and Night Traversability", 2024, "preprint", "10.48550/arxiv.2412.03173", "I", ""),
 ("B", "README documentation for TOMD: A Trail-based Off-road Multimodal Dataset for Traversable Pathway Segmentation under Challenging Illumination Conditions", 2025, "other", "10.15128/r1w08929988", "X", "documentación duplicada"),
 ("B", "Knowledge Distillation for Traversable Region Detection of LiDAR Scan in Off-Road Environments", 2023, "article", "10.3390/s24010079", "I", ""),
 ("B", "AnyTraverse: An off-road traversability framework with VLM and human operator in the loop", 2025, "preprint", "10.48550/arxiv.2506.16826", "I", ""),
 ("B", "TOMD: A Trail-based Off-road Multimodal Dataset for Traversable Pathway Segmentation under Challenging Illumination Conditions", 2025, "conference-paper", "10.1109/ijcnn64981.2025.11229344", "I", ""),
 ("B", "CaT: CAVS Traversability Dataset for Off-Road Autonomous Driving", 2022, "article", "10.1109/access.2022.3154419", "I", ""),
 ("B", "Traversability Risk Mapping Through Understory Density Estimation for Off-road Autonomous Ground Vehicles", 2025, "preprint", "10.36227/techrxiv.176403116.63200932/v1", "I", ""),
 ("B", "Semantic scene understanding and traversability estimation for off-road vehicles", 2021, "dissertation", "10.5281/zenodo.6325959", "I", ""),
 ("B", "A Comparison Study of Neural Network-Based Semantic Segmentation for Off-Road Traversability", 2022, "conference-paper", "10.31256/wt3yp1e", "I", ""),
 ("B", "Contrastive Label Disambiguation for Self-Supervised Terrain Traversability Learning in Off-Road Environments", 2025, "article", "10.1109/tits.2025.3611408", "D", "duplicado del marco A (Xue 2023)"),
 ("B", "Online self-supervised learning-based traversability analysis method for off-road autonomous driving", 2025, "conference-abstract", "10.1117/12.3068585", "I", ""),
 ("B", "Depth Image Based Off-Road Traversability Estimation for Unmanned Ground Vehicles Using Mobility Constraints", 2025, "conference-paper", "10.23919/iccas66577.2025.11301338", "I", ""),
]
# Codificacion provisional por abstract: doi -> (vista, M1, M2, M3, M4, entorno, ruta, nota). None = sin abstract accesible.
C = {
 "10.1109/lra.2023.3284356": ("ground", 1, 0, 1, 0, "off-road", 0, "Autoetiquetado con trayectorias pasadas; clasificador de una clase sobre imagen"),
 "10.52202/078357-0158": ("ground", 1, 1, 0, 0, "planetary", 0, "Segmentación semántica RGB más mapa de coste geométrico"),
 "10.1002/tee.70034": ("unclear", 1, 0, 1, 0, "off-road", 1, "Segmenta terrenos con una red y asigna costes de energía; RRT"),
 "10.1109/icara55094.2022.9738526": ("ground", 1, 1, 0, 1, "unclear", 0, "Fusión bayesiana de segmentación visual y LiDAR"),
 "10.1109/iros45743.2020.9341409": ("unclear", 0, 1, 1, 0, "planetary", 1, "Transitabilidad con cable para terreno 3D muy inclinado"),
 "10.1504/ijvp.2018.095297": ("unclear", 0, 0, 1, 0, "off-road", 0, "Ensayos instrumentados en lechos de arcilla y arena"),
 "10.1109/icra48891.2023.10161466": ("unclear", 1, 0, 0, 1, "planetary", 1, "Fusiona predicciones de tipo de terreno en una distribución de riesgo"),
 "10.1007/978-3-030-30487-4_50": None,
 "10.1002/rob.22175": ("ground", 0, 1, 1, 1, "off-road", 1, "Filtro que fusiona IMU, láser, cámara y odometría de patas"),
 "10.1002/rob.70097": ("ground", 1, 1, 0, 0, "off-road", 0, "Segmentación semántica y profundidad estéreo en un mapa 2,5D"),
 "10.3389/frobt.2022.887910": ("ground", 1, 1, 1, 1, "off-road", 1, "Sondea el terreno dudoso con un sensor de fuerza; visión más geometría"),
 "10.1109/lra.2025.3527285": ("unclear", 0, 0, 1, 1, "off-road", 0, "Red evidencial auto-supervisada con pérdida informada por la física"),
 "10.1016/j.ifacol.2016.10.083": ("ground", 1, 1, 0, 0, "farmland", 0, "Kinect: textura infrarroja y de profundidad para cinco suelos agrícolas"),
 "10.1299/jsmekanto.2017.23.817": None,
 "10.1016/j.engappai.2024.109339": None,
 "10.1109/lra.2022.3188100": ("ground", 0, 0, 1, 0, "unclear", 0, "Aprendizaje por refuerzo inverso con datos extero y propioceptivos"),
 "10.1007/978-3-319-29451-3_23": None,
 "10.1016/j.ins.2021.06.007": None,
 "10.11728/cjss2016.03.401": ("unclear", 0, 1, 1, 0, "planetary", 1, "Theta* con comprobación direccional de cabeceo y balanceo"),
 "10.1109/iros51168.2021.9636528": ("unclear", 0, 0, 1, 1, "off-road", 0, "Proceso gaussiano de transferencia con experiencia previa"),
 "10.1007/s42496-024-00238-0": None,
 "10.1007/s10514-024-10158-4": ("ground", 1, 0, 0, 0, "unclear", 0, "Preentrenamiento auto-supervisado en datos sintéticos; RGB"),
 "10.48550/arxiv.1907.06823": ("ground", 0, 1, 0, 0, "off-road", 0, "Cámara estéreo; segmentación por normales y análisis de planos"),
 "10.2139/ssrn.4941923": None,
 "10.1007/978-3-030-43890-6_8": None,
 "10.48550/arxiv.2508.01715": ("unclear", 1, 0, 0, 0, "off-road", 0, "Modelos de visión y lenguaje sin entrenamiento específico"),
 "10.1109/humanoids.2017.8239531": ("unclear", 0, 0, 0, 0, "unclear", 1, "Transitabilidad aprendida para sesgar un planificador; el abstract no da el método"),
 "10.1016/j.jterra.2021.11.003": None,
 "10.1016/j.pss.2021.105371": None,
 "10.1007/978-981-10-6890-4_10": None,
 "10.1109/tfr.2024.3464369": ("ground", 1, 1, 1, 0, "off-road", 0, "Predice transitabilidad y elevación con cámara y LiDAR; etiquetas a posteriori"),
 "10.48550/arxiv.2412.03173": ("ground", 1, 0, 0, 0, "off-road", 0, "Fusión térmica y RGB para día y noche"),
 "10.3390/s24010079": ("ground", 0, 1, 0, 0, "off-road", 0, "Destilación de conocimiento sobre imágenes de rango LiDAR"),
 "10.48550/arxiv.2506.16826": ("unclear", 1, 0, 0, 0, "off-road", 0, "Segmentación con modelo de visión y lenguaje y operador humano"),
 "10.1109/ijcnn64981.2025.11229344": ("ground", 1, 1, 1, 0, "off-road", 0, "Dataset multimodal (LiDAR, estéreo, IMU) y modelo de fusión"),
 "10.1109/access.2022.3154419": ("ground", 1, 0, 0, 0, "off-road", 0, "Dataset de imágenes off-road etiquetadas por capacidad del vehículo"),
 "10.36227/techrxiv.176403116.63200932/v1": ("ground", 0, 1, 0, 1, "off-road", 0, "Densidad de sotobosque a partir de nube de puntos LiDAR"),
 "10.5281/zenodo.6325959": ("ground", 1, 1, 0, 0, "off-road", 0, "Tesis: segmentación semántica con RGB, multiespectral o LiDAR"),
 "10.31256/wt3yp1e": ("ground", 1, 0, 0, 0, "off-road", 0, "Compara redes de segmentación semántica en un dataset off-road"),
 "10.1117/12.3068585": ("unclear", 0, 0, 1, 1, "off-road", 0, "Clustering auto-supervisado en línea con trayectorias históricas"),
 "10.23919/iccas66577.2025.11301338": ("ground", 0, 1, 0, 0, "off-road", 0, "Transitabilidad desde profundidad estimada con cámara monocular, sin LiDAR"),
}

df = pd.DataFrame(S, columns=["marco", "titulo", "anio", "tipo", "doi", "decision", "motivo"])
df.insert(0, "orden", range(1, len(df) + 1))
for i, col in enumerate(["vista", "M1", "M2", "M3", "M4", "entorno_abstract", "ruta", "nota"]):
    df[col] = [(C[d][i] if (dec == "I" and C.get(d) is not None) else None) for d, dec in zip(df.doi, df.decision)]
df["abstract"] = [("sí" if C.get(d) is not None else "no") if dec == "I" else "" for d, dec in zip(df.doi, df.decision)]
df.to_csv(os.path.join(out, "candidatos_terrestres.csv"), index=False)

print("Muestreados:", len(df), "| por marco:", df.marco.value_counts().to_dict())
print("Decisión:", df.decision.value_counts().to_dict())
print("Motivos de exclusión:", df[df.decision == "X"].motivo.str.replace(r" \(.*", "", regex=True).value_counts().to_dict())
inc = df[df.decision == "I"]
print("Incluidos:", len(inc), "| con abstract:", int((inc.abstract == "sí").sum()), "| sin abstract:", int((inc.abstract == "no").sum()), "| dudosos:", int(inc.motivo.str.startswith("dudoso").sum()))
cod = inc[inc.abstract == "sí"].copy()
for m in ["M1", "M2", "M3", "M4", "ruta"]:
    cod[m] = cod[m].astype(int)
print("Codificados:", len(cod), {m: int(cod[m].sum()) for m in ["M1", "M2", "M3", "M4", "ruta"]}, "| entorno:", cod.entorno_abstract.value_counts().to_dict(), "| vista:", cod.vista.value_counts().to_dict())
print("Años:", cod.anio.value_counts().sort_index().to_dict())

e3 = pd.read_csv(os.path.join(out, "esc_E3.csv"))
a = e3[e3.aer == 1]; g = e3[e3.aer == 0]
print("\n=== Qué pasaría (provisional): aéreos E3 frente a terrestres originales + candidatos codificados")
rows = []
for m, nm in (("M1", "Apariencia"), ("M2", "Geometría"), ("M3", "Propioceptivo"), ("M4", "Incertidumbre")):
    k1, n1 = int(a[m].sum()), len(a)
    for label, k2, n2 in (("21 originales", int(g[m].sum()), len(g)), ("candidatos", int(cod[m].sum()), len(cod)), ("originales + candidatos", int(g[m].sum()) + int(cod[m].sum()), len(g) + len(cod))):
        r = su.compare(k1, n1, k2, n2, bayes=False, boschloo=False)
        rows.append({"método": nm, "terrestres": label, "aéreo": f"{k1}/{n1} ({100 * k1 / n1:.0f}%)", "terrestre": f"{k2}/{n2} ({100 * k2 / n2:.0f}%)", "dif": round(100 * r["dif"]), "IC90": f"{100 * r['ic90'][0]:+.0f} a {100 * r['ic90'][1]:+.0f}", "p": round(r["fisher_p"], 3), "margen_eq_a10": round(100 * r["margen_eq_a10"])})
W = pd.DataFrame(rows); print(W.to_string(index=False)); W.to_csv(os.path.join(out, "candidatos_que_pasaria.csv"), index=False)
# originales frente a candidatos (efecto de la seleccion por citas y del codificador)
print("\n=== Terrestres originales frente a candidatos")
for m in ["M1", "M2", "M3", "M4"]:
    p = stats.fisher_exact([[int(g[m].sum()), len(g) - int(g[m].sum())], [int(cod[m].sum()), len(cod) - int(cod[m].sum())]])[1]
    print(f"  {m}: {int(g[m].sum())}/{len(g)} v {int(cod[m].sum())}/{len(cod)}  p={p:.3f}")
# asociacion apariencia-geometria en los candidatos (replica independiente)
r = su.assoc(cod.M1.values, cod.M2.values); print("\nM1-M2 en candidatos:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != "phi_ic90"})
allg = pd.concat([g[["M1", "M2"]], cod[["M1", "M2"]]]); r = su.assoc(allg.M1.values, allg.M2.values); print("M1-M2 en terrestres originales + candidatos:", round(r["phi"], 2), round(r["fisher_p"], 4), "n=", r["n"])
alls = pd.concat([e3[["M1", "M2"]], cod[["M1", "M2"]]]); r = su.assoc(alls.M1.values, alls.M2.values); print("M1-M2 en los 63 + candidatos:", round(r["phi"], 2), round(r["fisher_p"], 5), "n=", r["n"], [r[k] for k in ("a11", "a10", "a01", "a00")])
