from datetime import datetime, timezone

from .base import Job, Portal, matches, slugify, strip_html


def _date(epoch) -> str:
    try:
        return datetime.fromtimestamp(int(epoch), tz=timezone.utc).strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        return ""


def _range(low, high, prefix: str = "") -> str:
    try:
        low, high = int(float(low or 0)), int(float(high or 0))
    except (TypeError, ValueError):
        return ""
    return f"{prefix} {low:,} - {high:,}".strip() if high else ""


class Remotive(Portal):
    name, region, homepage = "Remotive", "Global", "https://remotive.com"

    def search(self, keyword, limit=25):
        data = self.get("https://remotive.com/api/remote-jobs", search=keyword, limit=limit).json()
        return [
            Job(
                title=j["title"],
                company=j["company_name"],
                url=j["url"],
                source=self.name,
                location=j.get("candidate_required_location", ""),
                description=strip_html(j.get("description", "")),
                skills=j.get("tags", []),
                salary=j.get("salary", ""),
                posted=j.get("publication_date", "")[:10],
                remote=True,
            )
            for j in data.get("jobs", [])[:limit]
        ]


class Arbeitnow(Portal):
    name, region, homepage = "Arbeitnow", "Global", "https://www.arbeitnow.com"

    def search(self, keyword, limit=25):
        jobs = []
        for page in (1, 2, 3):
            data = self.get("https://www.arbeitnow.com/api/job-board-api", page=page).json()
            for j in data.get("data", []):
                if matches(keyword, j["title"], " ".join(j.get("tags", [])), strip_html(j.get("description", ""), 3000)):
                    jobs.append(Job(
                        title=j["title"],
                        company=j["company_name"],
                        url=j["url"],
                        source=self.name,
                        location=j.get("location", ""),
                        description=strip_html(j.get("description", "")),
                        skills=j.get("tags", []),
                        posted=_date(j.get("created_at")),
                        remote=bool(j.get("remote")),
                    ))
            if len(jobs) >= limit:
                break
        return jobs[:limit]


class RemoteOK(Portal):
    name, region, homepage = "RemoteOK", "Global", "https://remoteok.com"

    def search(self, keyword, limit=25):
        data = self.get("https://remoteok.com/api", tag=slugify(keyword)).json()
        jobs = []
        for j in data[1:limit + 1]:
            jobs.append(Job(
                title=j.get("position", ""),
                company=j.get("company", ""),
                url=j.get("url", ""),
                source=self.name,
                location=j.get("location", "") or "Remote",
                description=strip_html(j.get("description", "")),
                skills=j.get("tags", []),
                salary=_range(j.get("salary_min"), j.get("salary_max"), "USD"),
                posted=(j.get("date") or "")[:10],
                remote=True,
            ))
        return jobs


class Jobicy(Portal):
    name, region, homepage = "Jobicy", "Global", "https://jobicy.com"

    def search(self, keyword, limit=25):
        data = self.get("https://jobicy.com/api/v2/remote-jobs", count=min(limit, 50), tag=keyword).json()
        jobs = []
        for j in data.get("jobs", [])[:limit]:
            jobs.append(Job(
                title=j.get("jobTitle", ""),
                company=j.get("companyName", ""),
                url=j.get("url", ""),
                source=self.name,
                location=j.get("jobGeo", ""),
                description=strip_html(j.get("jobDescription") or j.get("jobExcerpt", "")),
                skills=list(j.get("jobIndustry") or []),
                salary=_range(j.get("salaryMin"), j.get("salaryMax"), j.get("salaryCurrency") or ""),
                experience=j.get("jobLevel", ""),
                posted=(j.get("pubDate") or "")[:10],
                remote=True,
            ))
        return jobs


class Himalayas(Portal):
    name, region, homepage = "Himalayas", "Global", "https://himalayas.app"

    def search(self, keyword, limit=25):
        data = self.get("https://himalayas.app/jobs/api/search", q=keyword, limit=min(limit, 20)).json()
        jobs = []
        for j in data.get("jobs", [])[:limit]:
            jobs.append(Job(
                title=j.get("title", ""),
                company=j.get("companyName", ""),
                url=j.get("applicationLink") or j.get("guid", ""),
                source=self.name,
                location=", ".join(j.get("locationRestrictions") or []) or "Worldwide",
                description=strip_html(j.get("description") or j.get("excerpt", "")),
                skills=[c.replace("-", " ") for c in j.get("categories") or []],
                salary=_range(j.get("minSalary"), j.get("maxSalary"), j.get("currency") or ""),
                experience=", ".join(j.get("seniority") or []),
                posted=_date(j.get("pubDate")),
                remote=True,
            ))
        return jobs
