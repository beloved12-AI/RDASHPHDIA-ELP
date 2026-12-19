import json
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Set


@dataclass
class ProfileBenchmark:
    """Reference benchmark derived from Habib Adetona's LinkedIn Profile."""
    name: str = "Habib Adetona"
    role_title: str = (
        "Consultant Engineer (Power Systems & Industrial Automation) | "
        "ISO 45001:2018 Certified"
    )
    core_domains: Dict[str, Set[str]] = field(default_factory=lambda: {
        "Power Systems & Grid Operations": {
            "load flow", "power systems", "scada", "rtu", "plc", "hmi",
            "injection substation", "loto", "lockout/tagout", "redundancy",
            "resiliency", "voltage monitoring", "fault isolation",
            "contingency assessment", "ieee 118-bus", "upfc", "lvrt"
        },
        "Industrial Safety & Risk": {
            "iso 45001:2018", "nebosh", "job safety analysis", "jsa",
            "hazard assessment", "risk assessment", "health & safety",
            "risk register", "energy isolation"
        },
        "Cloud, DevOps & Systems": {
            "kubernetes", "docker swarm", "containerd", "tekton", "ci/cd",
            "jenkins", "kusto query language", "kql", "systems integration",
            "data center architecture", "json", "github"
        },
        "AI, Data & Research": {
            "pytorch", "tensorflow", "openvino", "prompt engineering",
            "ai agents", "simulated annealing", "particle swarm optimization",
            "power bi", "advanced data analysis", "r&d", "conversational ai",
            "model context protocol", "mcp"
        },
        "Cybersecurity & Reverse Engineering": {
            "reverse engineering", "ida", "ghidra", "linux", "x86_64",
            "assembly language", "digital forensics", "mobile security",
            "cloud next generation firewall"
        },
        "Management & Leadership": {
            "project management", "project planning", "project engineering",
            "team coordination", "budgeting", "business strategy",
            "culture change", "people management"
        }
    })
    key_certifications: Set[str] = field(default_factory=lambda: {
        "Distribution System Operator - Class I (NAPTIN)",
        "NEBOSH International General Certificate in Occupational Health and Safety",
        "ISO 45001:2018",
        "Microsoft Certified: Azure AI Fundamentals",
        "Microsoft Certified Systems Engineer: Security (MCSE)",
        "Microsoft Certified: Power Platform Fundamentals",
        "Microsoft Certified: Data Analyst Associate",
        "Microsoft Certified Trainer (MCT)",
        "Microsoft Certified Database Administrator (MCDBA)",
        "Google Project Management",
        "IBM Management Consultant",
        "Machine Learning Engineer (Google for Developers)",
        "AI for Telecommunications (AI CERTS)",
        "Reverse Engineering with IDA, Ghidra, Linux and x86_64 (Packt)",
        "Cyber Security: Digital Forensics (Macquarie University)",
        "Prompt Engineering (Vanderbilt University)",
        "Trustworthy Generative AI (Vanderbilt University)",
        "IAENG Membership"
    })
    recommended_actions_map: Dict[str, str] = field(default_factory=lambda: {
        "Power Systems & Grid Operations": (
            "Cross-train on ~1 GW load flow coordination, LOTO verification, "
            "and IEEE 118-bus contingency modeling."
        ),
        "Industrial Safety & Risk": (
            "Pursue NEBOSH IGC or ISO 45001:2018 gap-analysis training and "
            "standardize Job Safety Analysis (JSA) checklists."
        ),
        "Cloud, DevOps & Systems": (
            "Build CI/CD deployment fluency with Kubernetes, Docker Swarm, "
            "Tekton, and Containerd for resilient industrial monitoring."
        ),
        "AI, Data & Research": (
            "Upskill in PyTorch/TensorFlow, hybrid optimization (PSO/Simulated Annealing), "
            "and AI-driven SCADA/telemetry analytics."
        ),
        "Cybersecurity & Reverse Engineering": (
            "Complete foundational training in OT/IT security, digital forensics, "
            "and binary analysis (IDA/Ghidra) for critical infrastructure defense."
        ),
        "Management & Leadership": (
            "Develop structured project engineering and risk-management habits "
            "using Google Project Management or IBM consulting frameworks."
        )
    })


@dataclass
class EmployeeInput:
    """Employee profile to evaluate against the benchmark."""
    employee_id: str
    full_name: str
    role: str
    skills: List[str]
    certifications: List[str]
    years_experience: float = 0.0


@dataclass
class EvaluationReport:
    """Structured output report for RDASHPHDIA-ELP."""
    employee_id: str
    full_name: str
    role: str
    overall_match_score: float
    domain_scores: Dict[str, float]
    strengths: List[str]
    weaknesses: List[str]
    matched_certifications: List[str]
    missing_priority_certifications: List[str]
    recommendations: List[str]


class EmployeeEvaluator:
    def __init__(self, benchmark: ProfileBenchmark | None = None):
        self.benchmark = benchmark or ProfileBenchmark()

    @staticmethod
    def _normalize(items: List[str]) -> Set[str]:
        return {item.strip().lower() for item in items if item.strip()}

    def evaluate(self, employee: EmployeeInput) -> EvaluationReport:
        emp_skills = self._normalize(employee.skills)
        emp_certs = self._normalize(employee.certifications)

        domain_scores: Dict[str, float] = {}
        strengths: List[str] = []
        weaknesses: List[str] = []
        recommendations: List[str] = []

        # 1. Evaluate domain strengths & weaknesses
        for domain, req_skills in self.benchmark.core_domains.items():
            matched = emp_skills.intersection(req_skills)
            # Also support partial substring matching (e.g., "scada" in "scada systems")
            for es in emp_skills:
                for rs in req_skills:
                    if rs in es or es in rs:
                        matched.add(rs)

            score = round((len(matched) / len(req_skills)) * 100, 1)
            domain_scores[domain] = score

            if score >= 35.0:
                strengths.append(
                    f"{domain} ({score}% match; e.g., {', '.join(sorted(list(matched))[:4])})"
                )
            else:
                weaknesses.append(f"{domain} ({score}% match — skill gap detected)")
                recommendations.append(
                    f"[{domain}] {self.benchmark.recommended_actions_map[domain]}"
                )

        # 2. Evaluate certifications against benchmark
        matched_certs: List[str] = []
        missing_certs: List[str] = []

        for cert in sorted(self.benchmark.key_certifications):
            cert_lower = cert.lower()
            if any(
                ec in cert_lower or cert_lower in ec
                for ec in emp_certs
            ):
                matched_certs.append(cert)
            else:
                missing_certs.append(cert)

        # Keep top 5 priority missing certifications in the recommendation output
        priority_missing = missing_certs[:5]

        # 3. Compute overall weighted score (70% domains, 30% certifications)
        avg_domain_score = (
            sum(domain_scores.values()) / len(domain_scores)
            if domain_scores else 0.0
        )
        cert_score = (
            (len(matched_certs) / len(self.benchmark.key_certifications)) * 100
            if self.benchmark.key_certifications else 0.0
        )
        overall_score = round((avg_domain_score * 0.7) + (cert_score * 0.3), 1)

        if employee.years_experience < 3:
            recommendations.append(
                "[Experience] Assign under a senior mentor (e.g., Load Flow Coordinator or "
                "Consultant Engineer) to accelerate field troubleshooting and commissioning exposure."
            )

        return EvaluationReport(
            employee_id=employee.employee_id,
            full_name=employee.full_name,
            role=employee.role,
            overall_match_score=overall_score,
            domain_scores=domain_scores,
            strengths=strengths,
            weaknesses=weaknesses,
            matched_certifications=matched_certs,
            missing_priority_certifications=priority_missing,
            recommendations=recommendations,
        )

    def to_json(self, report: EvaluationReport) -> str:
        return json.dumps(asdict(report), indent=2)


if __name__ == "__main__":
    # Example usage
    sample_employee = EmployeeInput(
        employee_id="EMP-001",
        full_name="Sample Engineer",
        role="Junior Substation Engineer",
        skills=[
            "SCADA", "PLC", "HMI", "LOTO", "Load Flow",
            "Power Systems", "Risk Assessment", "Project Management",
            "GitHub", "JSON"
        ],
        certifications=[
            "ISO 45001:2018",
            "Google Project Management",
            "IAENG Membership"
        ],
        years_experience=2.5,
    )

    evaluator = EmployeeEvaluator()
    report = evaluator.evaluate(sample_employee)
    print(evaluator.to_json(report))
