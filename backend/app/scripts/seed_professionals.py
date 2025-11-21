"""
Seed script to populate the professionals database with sample data
"""
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.professional import Professional, ProfessionalType


def seed():
    """Seed the professionals database with sample lawyers and mediators"""
    db: Session = SessionLocal()

    try:
        # Check if data already exists
        existing = db.query(Professional).first()
        if existing:
            print("Professionals data already exists. Skipping seed.")
            return

        professionals_data = [
            # Italy
            {
                "full_name": "Avv. Maria Rossi",
                "professional_type": ProfessionalType.LAWYER,
                "email": "maria.rossi@legalstudio.it",
                "phone": "+39 06 1234567",
                "website": "https://legalstudio.it",
                "country": "IT",
                "city": "Rome",
                "region": "Lazio",
                "postal_code": "00100",
                "specialties": "inheritance_law,family_law",
                "jurisdiction": "Italy",
                "languages": "it,en",
                "bio": "Experienced inheritance law specialist with 15 years of practice in Rome.",
                "years_experience": 15,
                "is_verified": True
            },
            {
                "full_name": "Dr. Giuseppe Bianchi",
                "professional_type": ProfessionalType.MEDIATOR,
                "email": "g.bianchi@mediation.it",
                "phone": "+39 02 9876543",
                "country": "IT",
                "city": "Milan",
                "region": "Lombardia",
                "postal_code": "20100",
                "specialties": "family_law,mediation",
                "jurisdiction": "Italy",
                "languages": "it,en,de",
                "bio": "Certified family mediator specializing in inheritance disputes.",
                "years_experience": 10,
                "is_verified": True
            },
            # Spain
            {
                "full_name": "Abogada Elena García",
                "professional_type": ProfessionalType.LAWYER,
                "email": "elena.garcia@legales.es",
                "phone": "+34 91 1234567",
                "country": "ES",
                "city": "Madrid",
                "region": "Madrid",
                "postal_code": "28001",
                "specialties": "inheritance_law,property_law",
                "jurisdiction": "Spain",
                "languages": "es,en",
                "bio": "Specialized in cross-border inheritance cases.",
                "years_experience": 12,
                "is_verified": True
            },
            {
                "full_name": "Juan Martínez",
                "professional_type": ProfessionalType.MEDIATOR,
                "email": "j.martinez@mediacion.es",
                "phone": "+34 93 9876543",
                "country": "ES",
                "city": "Barcelona",
                "region": "Catalonia",
                "postal_code": "08001",
                "specialties": "mediation,family_law",
                "jurisdiction": "Spain",
                "languages": "es,ca,en",
                "bio": "Professional mediator with expertise in family disputes.",
                "years_experience": 8,
                "is_verified": True
            },
            # France
            {
                "full_name": "Maître Sophie Dupont",
                "professional_type": ProfessionalType.LAWYER,
                "email": "sophie.dupont@avocat.fr",
                "phone": "+33 1 12345678",
                "country": "FR",
                "city": "Paris",
                "region": "Île-de-France",
                "postal_code": "75001",
                "specialties": "inheritance_law,family_law",
                "jurisdiction": "France",
                "languages": "fr,en",
                "bio": "Avocat spécialisé en droit des successions.",
                "years_experience": 20,
                "is_verified": True
            },
            {
                "full_name": "Pierre Leblanc",
                "professional_type": ProfessionalType.MEDIATOR,
                "email": "p.leblanc@mediation.fr",
                "phone": "+33 4 98765432",
                "country": "FR",
                "city": "Lyon",
                "region": "Auvergne-Rhône-Alpes",
                "postal_code": "69001",
                "specialties": "mediation",
                "jurisdiction": "France",
                "languages": "fr,en,it",
                "bio": "Médiateur certifié avec 12 ans d'expérience.",
                "years_experience": 12,
                "is_verified": True
            },
            # Germany
            {
                "full_name": "Rechtsanwalt Hans Schmidt",
                "professional_type": ProfessionalType.LAWYER,
                "email": "h.schmidt@kanzlei.de",
                "phone": "+49 30 12345678",
                "country": "DE",
                "city": "Berlin",
                "region": "Berlin",
                "postal_code": "10115",
                "specialties": "inheritance_law,property_law",
                "jurisdiction": "Germany",
                "languages": "de,en",
                "bio": "Spezialist für Erbrecht und Vermögensauseinandersetzung.",
                "years_experience": 18,
                "is_verified": True
            },
            {
                "full_name": "Anna Weber",
                "professional_type": ProfessionalType.MEDIATOR,
                "email": "a.weber@mediation.de",
                "phone": "+49 89 98765432",
                "country": "DE",
                "city": "Munich",
                "region": "Bavaria",
                "postal_code": "80331",
                "specialties": "mediation,family_law",
                "jurisdiction": "Germany",
                "languages": "de,en,fr",
                "bio": "Zertifizierte Mediatorin für Familien- und Erbschaftsstreitigkeiten.",
                "years_experience": 9,
                "is_verified": True
            },
            # Belgium
            {
                "full_name": "Advocaat Jan Vandenberghe",
                "professional_type": ProfessionalType.LAWYER,
                "email": "jan.v@lawfirm.be",
                "phone": "+32 2 1234567",
                "country": "BE",
                "city": "Brussels",
                "region": "Brussels",
                "postal_code": "1000",
                "specialties": "inheritance_law",
                "jurisdiction": "Belgium",
                "languages": "nl,fr,en",
                "bio": "Specialized in Belgian and European inheritance law.",
                "years_experience": 14,
                "is_verified": True
            },
            # Netherlands
            {
                "full_name": "Advocaat Emma de Vries",
                "professional_type": ProfessionalType.LAWYER,
                "email": "e.devries@legal.nl",
                "phone": "+31 20 1234567",
                "country": "NL",
                "city": "Amsterdam",
                "region": "North Holland",
                "postal_code": "1012",
                "specialties": "inheritance_law,family_law",
                "jurisdiction": "Netherlands",
                "languages": "nl,en,de",
                "bio": "Advocaat erfrecht met ruime ervaring.",
                "years_experience": 11,
                "is_verified": True
            },
        ]

        # Create professionals
        for prof_data in professionals_data:
            professional = Professional(**prof_data)
            db.add(professional)

        db.commit()
        print(f"Successfully seeded {len(professionals_data)} professionals")

    except Exception as e:
        print(f"Error seeding professionals: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
