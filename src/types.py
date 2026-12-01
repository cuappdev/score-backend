from graphene import ID, DateTime, ObjectType, Field, String, List, Int, Union

from src.models.article import Article
from src.models.youtube_video import YoutubeVideo


class FavoriteTeamType(ObjectType):
    """A Cornell team identified by its gender and sport."""

    gender = String(required=True)
    sport = String(required=True)


class UserType(ObjectType):
    """Public application-user fields returned after authentication."""

    id = ID(required=True)
    email = String()
    name = String()
    favorite_teams = List(FavoriteTeamType, required=True)
    bookmarked_highlight_ids = List(String, required=True)

    @staticmethod
    def resolve_id(user, info):
        return str(user.id)


class ReportType(ObjectType):
    """A user-submitted bug or data-quality report."""

    id = String(required=True)
    issue = String(required=True)
    sport = String()
    description = String()
    created_at = DateTime(required=True)

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

class TeamType(ObjectType):
    """
    A GraphQL type representing a team.

    Attributes:
        - `id`: The ID of the team (optional).
        - `color`: The color of the team.
        - `image`: The image of the team (optional).
        - `b64_image`: The base64 encoded image of the team (optional).
        - `name`: The name of the team.
    """

    id = String(required=False)
    color = String(required=True)
    image = String(required=False)
    b64_image = String(required=False)
    name = String(required=True)

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

class ScoringSummaryType(ObjectType):
    """
    Represents a single scoring summary entry in a game.

    Attributes:
        - `time`: The time at which the scoring event occurred.
        - `team`: The name of the team that scored.
        - `description`: A description of the scoring event.
    """
    time = String()
    team = String()
    description = String()

class BoxScoreEntryType(ObjectType):
    """
    Represents an individual entry in the box score of a game.

    Attributes:
        - `play_id`: Sidearm's stable id for the play, when it came from a live feed.
        - `team`: The team involved in the scoring event.
        - `period`: The period or inning of the event.
        - `time`: The time of the scoring event.
        - `description`: A description of the play or scoring event.
        - `scorer`: The name of the scorer.
        - `assist`: The name of the assisting player.
        - `score_by`: Indicates which team scored.
        - `cor_score`: Cornell's score at the time of the event.
        - `opp_score`: Opponent's score at the time of the event.
    """
    
    play_id = String(required=False)
    team = String(required=False)
    period = String(required=False)
    time = String(required=False)
    description = String(required=False)
    scorer = String(required=False)
    assist = String(required=False)
    score_by = String(required=False)
    cor_score = Int(required=False)
    opp_score = Int(required=False)

class ScoreBreakdownType(ObjectType):
    """
    Represents the score breakdown for each period in a game.

    Attributes:
        - `scores`: A list of scores for each period of the game.
    """
    scores = List(String)

class GameType(ObjectType):
    """
    A GraphQL type representing a game.

    Attributes:
        - `id`: The ID of the game (optional).
        - `city`: The city of the game.
        - `date`: The date of the game.
        - `gender`: The gender of the game.
        - `location`: The location of the game. (optional)
        - `opponent_id`: The id of the opposing team.
        - `result`: The result of the game. (optional)
        - `sport`: The sport of the game.
        - `state`: The state of the game.
        - `time`: The time of the game. (optional)
        - `box_score`: The box score of the game.
        - `score_breakdown`: The score breakdown of the game.
        - `ticket_link`: The ticket link of the game. (optional)
        - `recap_link`: The recap article link. (optional)
        - `recap_article_title`: The recap article title. (optional)
        - `recap_article_image`: The recap article image. (optional)
        - `recap_published_at`: The recap article publication date. (optional)
    """

    id = String(required=False)
    city = String(required=True)
    date = String(required=True)
    gender = String(required=True)
    location = String(required=False)
    opponent_id = String(required=True)
    result = String(required=False)
    sport = String(required=True)
    state = String(required=True)
    time = String(required=False)
    box_score = List(BoxScoreEntryType, required=False)
    score_breakdown = List(List(String), required=False)
    team = Field(TeamType, required=False)
    utc_date = String(required=False)
    ticket_link = String(required=False)
    recap_link = String(required=False)
    recap_article_title = String(required=False)
    recap_article_image = String(required=False)
    recap_published_at = String(required=False)
    def __init__(
        self, id, city, date, gender, location, opponent_id, result, sport, state, time, box_score=None, score_breakdown=None, utc_date=None, ticket_link=None, recap_link=None, recap_article_title=None, recap_article_image=None, recap_published_at=None
    ):
        self.id = id    
        self.city = city
        self.date = date
        self.gender = gender
        self.location = location
        self.opponent_id = opponent_id
        self.result = result
        self.sport = sport
        self.state = state
        self.time = time
        self.box_score = box_score
        self.score_breakdown = score_breakdown
        self.utc_date = utc_date
        self.ticket_link = ticket_link
        self.recap_link = recap_link
        self.recap_article_title = recap_article_title
        self.recap_article_image = recap_article_image
        self.recap_published_at = recap_published_at
    @staticmethod
    def team_to_team_type(team_obj):
        if team_obj is None:
            return None
        return TeamType(
            id=str(team_obj.id),
            color=team_obj.color,
            image=team_obj.image,
            b64_image=team_obj.b64_image,
            name=team_obj.name
        )

    def resolve_team(parent, info):
        # getting team id - team could be None in older data
        team_id = parent.team if parent.team is not None else parent.opponent_id
        if team_id and isinstance(team_id, str):
            # promise to get team object once    the dataloader is ready
            promise = info.context["team_loader"].load(team_id)
            return promise.then(GameType.team_to_team_type)
        return None

class YoutubeVideoType(ObjectType):
    """
    A GraphQL type representing a YouTube video.

    Attributes:
        - id: The YouTube video ID (optional).
        - title: The title of the video.
        - description: The description of the video.
        - thumbnail: The URL of the video's thumbnail. (optional)
        - url: The URL to the video.
        - published_at: The date and time the video was published.
        - duration: The duration of the video (optional).
        - sport: The sport the video covers (optional).
        - gender: The team the video covers, "Mens" or "Womens" (optional).
        - sportsType: Deprecated alias for sport.
    """
    id = String(required=False)
    title = String(required=True)
    description = String(required=True)
    thumbnail = String(required=True)
    b64_thumbnail = String(required=False)
    url = String(required=True)
    published_at = String(required=True)
    duration = String(required=False)
    sport = String(required=False)
    gender = String(required=False)
    sportsType = String(required=False)

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

    def resolve_sport(video, info):
        """
        The stored sport, falling back to the title for videos saved before the
        field existed.
        """
        from src.utils.helpers import extract_sport_from_title
        return getattr(video, "sport", None) or extract_sport_from_title(video.title)

    def resolve_gender(video, info):
        """
        The stored gender, falling back to the title for videos saved before the
        field existed.
        """
        from src.utils.helpers import extract_gender_from_title
        sport = YoutubeVideoType.resolve_sport(video, info)
        return getattr(video, "gender", None) or extract_gender_from_title(video.title, sport)

    def resolve_sportsType(video, info):
        """
        Deprecated: kept so existing clients keep working. Use `sport`.
        """
        return YoutubeVideoType.resolve_sport(video, info)

class ArticleType(ObjectType):
    """
    A GraphQL type representing a news article.

    Attributes:
        - title: The title of the article
        - image: The filename of the article's main image
        - sports_type: The specific sport category
        - gender: The team the article covers, "Mens" or "Womens" (optional)
        - published_at: The publication date
        - url: The URL to the full article
    """
    id = String()
    title = String(required=True)
    image = String()
    sports_type = String(required=True)
    gender = String(required=False)
    published_at = String(required=True)
    url = String(required=True)

    def resolve_gender(article, info):
        """
        The stored gender, falling back to the title for articles saved before
        the field existed.
        """
        from src.utils.helpers import extract_gender_from_title
        return getattr(article, "gender", None) or extract_gender_from_title(
            article.title, getattr(article, "sports_type", None)
        )

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

    @staticmethod
    def resolve_id(article, info):
        return str(article.id) if article.id is not None else None


class HighlightType(Union):
    """A bookmarked highlight, either a YouTube video or an article."""

    class Meta:
        types = (YoutubeVideoType, ArticleType)

    @classmethod
    def resolve_type(cls, instance, info):
        if isinstance(instance, YoutubeVideo):
            return YoutubeVideoType
        if isinstance(instance, Article):
            return ArticleType
        return None
