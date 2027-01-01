from nonebot import get_plugin_config
from nonebot.adapters.discord.config import Config as dc_Config
from pydantic import BaseModel


class Link(BaseModel):
    qq_bot_id: str | None = None
    dc_bot_id: str | None = None
    dc_guild_id: int
    dc_channel_id: int
    qq_group_id: int


class LinkWithoutWebhook(Link):
    webhook_id: int | None = None
    webhook_token: str | None = None


class LinkWithWebhook(Link):
    webhook_id: int
    webhook_token: str


class Config(BaseModel):
    dcqq_relay_channel_links: list[LinkWithoutWebhook] = []
    """QQ群绑定"""
    dcqq_relay_unmatch_beginning: list[str] = ["/"]
    """不转发的消息开头"""
    dcqq_relay_only_to_me: bool = False
    dcqq_relay_hide_id: bool = False
    """隐藏发送者与被提及用户的 ID / QQ号"""


plugin_config = get_plugin_config(Config)
channel_links = plugin_config.dcqq_relay_channel_links
unmatch_beginning = plugin_config.dcqq_relay_unmatch_beginning
only_to_me = plugin_config.dcqq_relay_only_to_me
hide_id = plugin_config.dcqq_relay_hide_id
discord_proxy = get_plugin_config(dc_Config).discord_proxy
