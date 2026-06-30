from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class EducationSchema(BaseModel):

    model_config = ConfigDict(extra="ignore")

    degree: Optional[str] = None
    institution: Optional[str] = None

    start_year: Optional[int | str] = None
    end_year: Optional[int | str] = None

    cgpa: Optional[float] = None


class ExperienceSchema(BaseModel):

    model_config = ConfigDict(extra="ignore")

    job_title: Optional[str] = None
    company: Optional[str] = None

    start_year: Optional[int | str] = None
    end_year: Optional[int | str] = None

    description: Optional[str] = None


class ProjectSchema(BaseModel):

    model_config = ConfigDict(extra="ignore")

    name: Optional[str] = None

    description: Optional[str] = None

    technologies: list[str] = Field(default_factory=list)


class ResumeFallbackSchema(BaseModel):

    model_config = ConfigDict(extra="ignore")

    education: list[EducationSchema] = Field(default_factory=list)

    experience: list[ExperienceSchema] = Field(default_factory=list)

    projects: list[ProjectSchema] = Field(default_factory=list)