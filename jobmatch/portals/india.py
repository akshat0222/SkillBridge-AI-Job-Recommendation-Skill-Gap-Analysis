import json
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .base import Job, Portal, slugify, strip_html


def _text(node, selector: str) -> str:
    element = node.select_one(selector)
    return element.get_text(" ", strip=True) if element else ""


class Internshala(Portal):
    name, region, homepage = "Internshala", "India", "https://internshala.com"

    def search(self, keyword, limit=25):
        html = self.get(f"https://internshala.com/jobs/{slugify(keyword)}-jobs/").text
        soup = BeautifulSoup(html, "html.parser")
        jobs = []
        for card in soup.select("div.individual_internship[internshipid]")[:limit]:
            link = card.select_one("a.job-title-href")
            if not link:
                continue
            location = ", ".join(a.get_text(strip=True) for a in card.select(".locations a"))
            meta = [s.get_text(" ", strip=True) for s in card.select(".row-1-item span.desktop, .row-1-item > span")]
            jobs.append(Job(
                title=link.get_text(strip=True),
                company=_text(card, ".company-name"),
                url=urljoin(self.homepage, link["href"]),
                source=self.name,
                location=location,
                description=_text(card, ".about_job .text"),
                skills=[s.get_text(strip=True) for s in card.select(".job_skill")],
                salary=next((m for m in meta if "₹" in m), ""),
                experience=next((m for m in meta if "year(s)" in m.lower() and "₹" not in m), ""),
                posted=_text(card, ".color-labels span"),
                remote="home" in location.lower(),
            ))
        return jobs


class Shine(Portal):
    name, region, homepage = "Shine", "India", "https://www.shine.com"

    def search(self, keyword, limit=25):
        html = self.get(f"https://www.shine.com/job-search/{slugify(keyword)}-jobs").text
        soup = BeautifulSoup(html, "html.parser")
        jobs = []
        for card in soup.select("article[class*=result-card_card__]")[:limit]:
            link = card.select_one("h2 a")
            if not link:
                continue
            meta = [m.get_text(strip=True) for m in card.select("[class*=result-card_meta-text__]")]
            meta += [""] * (3 - len(meta))
            jobs.append(Job(
                title=link.get_text(strip=True),
                company=_text(card, "[class*=result-card_company__]"),
                url=urljoin(self.homepage, link["href"].split("?")[0]),
                source=self.name,
                location=meta[2],
                skills=[s.get_text(strip=True) for s in card.select("[class*=result-card_skills-item__]")],
                salary="" if "disclosed" in meta[1].lower() else meta[1],
                experience=meta[0],
                posted=_text(card, "[class*=result-card_posted__]"),
            ))
        return jobs


class Freshersworld(Portal):
    name, region, homepage = "Freshersworld", "India", "https://www.freshersworld.com"

    def search(self, keyword, limit=25):
        html = self.get(f"https://www.freshersworld.com/jobs/jobsearch/{slugify(keyword)}-jobs").text
        soup = BeautifulSoup(html, "html.parser")
        jobs = []
        for card in soup.select("div.job-container[job_display_url]")[:limit]:
            title = card.select_one(".seo_title")
            title_text = title.find(string=True, recursive=False).strip() if title else ""
            jobs.append(Job(
                title=title_text or _text(card, ".job-new-title"),
                company=_text(card, ".company-name"),
                url=card["job_display_url"],
                source=self.name,
                location=_text(card, ".job-location"),
                description=_text(card, ".desc"),
                salary=_text(card, ".qualifications") if "monthly" in _text(card, ".qualifications").lower() else "",
                experience=_text(card, ".experience"),
                posted=_text(card, ".ago-text") or _text(card, ".job_posted_on"),
            ))
        return jobs


class Cutshort(Portal):
    name, region, homepage = "Cutshort", "India", "https://cutshort.io"

    def search(self, keyword, limit=25):
        html = self.get(f"https://cutshort.io/jobs/{slugify(keyword)}-jobs").text
        soup = BeautifulSoup(html, "html.parser")
        script = soup.find("script", id="__NEXT_DATA__")
        if not script:
            return []
        page_props = json.loads(script.text).get("props", {}).get("pageProps") or {}
        queries = (page_props.get("dehydratedState") or {}).get("queries") or []
        raw_jobs = next(
            (q["state"]["data"]["data"]["pageData"]["jobs"] for q in queries
             if isinstance(q.get("state", {}).get("data"), dict)
             and "pageData" in (q["state"]["data"].get("data") or {})),
            [],
        )
        jobs = []
        for j in raw_jobs[:limit]:
            facts = j.get("jobFactSummary") or {}
            jobs.append(Job(
                title=j.get("headline", ""),
                company=(j.get("companyDetails") or {}).get("name", ""),
                url=j.get("publicUrl", ""),
                source=self.name,
                location=j.get("locationsText", ""),
                description=strip_html(j.get("sanitizedComment", "")),
                skills=j.get("allSkills", []),
                salary=j.get("salaryRangeText", ""),
                experience=facts.get("experience", ""),
                posted=(facts.get("postedDate") or "")[:10],
                remote="remote" in (j.get("remoteType") or ""),
            ))
        return jobs
