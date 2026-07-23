from django.core.management.base import BaseCommand
from proposal.models import LiteraturePaper

SEED_PAPERS = [
    {
        "title": "Deep Convolutional Neural Networks for Plant Disease Detection in Agriculture",
        "authors": "S. Sharma, A. Kumar, P. Singh",
        "year": 2022,
        "doi": "10.1016/j.compag.2022.106821",
        "domain": "Agriculture & Deep Learning",
        "abstract": "Pest and crop disease detection using computer vision has advanced rapidly. However, existing studies ignore low-light images and uncontrolled field environments, causing significant accuracy drops under real-world farming conditions."
    },
    {
        "title": "IoT-Based Precision Agriculture and Crop Health Monitoring Systems",
        "authors": "R. Patel, V. Verma, M. Rao",
        "year": 2023,
        "doi": "10.1109/JIOT.2023.3241092",
        "domain": "IoT & Agriculture",
        "abstract": "Internet of Things sensors provide continuous soil and environmental telemetry. A key limitation is high energy consumption in remote sensor nodes and lack of automated edge AI classification."
    },
    {
        "title": "Transformer-Based Natural Language Processing for Automated Research Literature Synthesis",
        "authors": "A. Gupta, M. Vasudevan, K. Raman",
        "year": 2023,
        "doi": "10.18653/v1/2023.acl-main.412",
        "domain": "NLP & Artificial Intelligence",
        "abstract": "Large language models can extract structured claims from scientific articles. However, fine-grained research gap identification and hallucination mitigation remain open challenges in complex interdisciplinary domains."
    },
    {
        "title": "Retrieval-Augmented Generation for Scientific Domain Question Answering",
        "authors": "E. Chen, R. Zhang, T. Hoffman",
        "year": 2024,
        "doi": "10.1145/3637528.3637540",
        "domain": "Artificial Intelligence & RAG",
        "abstract": "Combining dense vector retrievers with generative language models reduces factual inaccuracies. Nevertheless, current benchmark datasets ignore table schema reasoning and unstructured mathematical formulas."
    },
    {
        "title": "AI-Driven Smart Grid Energy Management and Load Forecasting",
        "authors": "N. Deshmukh, S. Joshi, H. Mehta",
        "year": 2021,
        "doi": "10.1016/j.apenergy.2021.117492",
        "domain": "Renewable Energy & ML",
        "abstract": "Machine learning enables real-time solar and wind power forecasting. Note that short-term volatility under extreme weather events remains a bottleneck for microgrid stability."
    },
    {
        "title": "Federated Learning for Privacy-Preserving Healthcare Informatics",
        "authors": "K. Iyer, L. Fernandez, D. Park",
        "year": 2023,
        "doi": "10.1038/s41746-023-00812-7",
        "domain": "Healthcare & Machine Learning",
        "abstract": "Federated algorithms allow multi-hospital collaborative model training without centralizing patient data. However, non-IID data distribution across clinical sites leads to degraded local model convergence."
    },
    {
        "title": "Edge AI and Computer Vision for Drone-Based Infrastructure Inspection",
        "authors": "B. Reddy, C. Nair, V. Kulkarni",
        "year": 2022,
        "doi": "10.1016/j.autcon.2022.104310",
        "domain": "Robotics & Computer Vision",
        "abstract": "Unmanned aerial vehicles equipped with deep neural networks detect structural micro-cracks in bridges. However, real-time inference on low-power onboard hardware suffers from thermal throttling."
    },
    {
        "title": "Cybersecurity Anomaly Detection in Industrial Control Systems using Graph Neural Networks",
        "authors": "M. Banerjee, S. Roy, A. Bose",
        "year": 2023,
        "doi": "10.1109/TIFS.2023.3289012",
        "domain": "Cybersecurity & Graph AI",
        "abstract": "Graph representation learning detects malicious payload injection in SCADA networks. A major gap is the scarcity of labeled zero-day attack traces for training."
    },
    {
        "title": "Multimodal Deep Learning for Early Detection of Cardiovascular Diseases",
        "authors": "P. Agarwal, S. Pillai, R. Chatterji",
        "year": 2024,
        "doi": "10.1109/JBHI.2024.3358102",
        "domain": "Healthcare & Deep Learning",
        "abstract": "Fusing ECG signal telemetry with spatial echocardiogram video sequences improves diagnostic specificity. However, existing datasets exhibit severe demographic bias against rural patient cohorts."
    },
    {
        "title": "Quantum-Resistant Cryptography Algorithms for Secure Smart Cities",
        "authors": "T. Sen, V. Bhat, G. Nambiar",
        "year": 2023,
        "doi": "10.1145/3580305.3580318",
        "domain": "Cybersecurity & Cryptography",
        "abstract": "Lattice-based encryption protects IoT telecommunication channels against post-quantum adversary decryption. High computational overhead on embedded microcontrollers remains an unresolved bottleneck."
    }
]


class Command(BaseCommand):
    help = 'Seeds the database with a curated corpus of scientific literature papers for RAG testing.'

    def handle(self, *args, **options):
        count = 0
        for item in SEED_PAPERS:
            paper, created = LiteraturePaper.objects.get_or_create(
                doi=item['doi'],
                defaults=item
            )
            if created:
                count += 1

        self.stdout.write(
            self.style.SUCCESS(f'Successfully seeded {count} literature papers (Total in DB: {LiteraturePaper.objects.count()}).')
        )
