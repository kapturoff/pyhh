export default function pluralizeVacancies(n: number): string {
  const abs = Math.abs(n) % 100;
  const mod10 = abs % 10;

  if (abs >= 11 && abs <= 19) {
    return "вакансий";
  }

  if (mod10 === 1) {
    return "вакансия";
  }

  if (mod10 >= 2 && mod10 <= 4) {
    return "вакансии";
  }

  return "вакансий";
}
