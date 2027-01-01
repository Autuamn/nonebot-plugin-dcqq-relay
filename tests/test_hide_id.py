from unittest.mock import patch

from tests.conftest import create_bot
from tests.data import (
    get_test_links,
    group_message_event,
    guild_member,
    guild_message_create_event,
)

from nonebot.adapters.discord import MessageSegment as DCMessageSegment
from nonebot.adapters.onebot.v11 import (
    Message as QQMessage,
    MessageSegment as QQMessageSegment,
)
from nonebot.adapters.onebot.v11.event import Reply, Sender
from nonebug import App
import pytest


@pytest.mark.asyncio
async def test_hide_id_config_default_is_false(app: App) -> None:
    from nonebot_plugin_dcqq_relay.config import Config

    assert Config().dcqq_relay_hide_id is False


@pytest.mark.asyncio
async def test_hide_id_qq_to_dc(app: App) -> None:
    from nonebot_plugin_dcqq_relay.config import plugin_config
    from nonebot_plugin_dcqq_relay.qq_to_dc import MessageBuilder, create_qq_to_dc

    async with app.test_api() as ctx:
        qq_bot, dc_bot = create_bot(ctx)
        link = get_test_links()[0]
        event = group_message_event()

        with patch.object(plugin_config, "dcqq_relay_hide_id", True):
            with patch(
                "nonebot_plugin_dcqq_relay.qq_to_dc.get_bots",
                return_value={dc_bot.self_id: dc_bot},
            ):
                ctx.should_call_api(
                    api="execute_webhook",
                    data={
                        "webhook_id": link.webhook_id,
                        "token": link.webhook_token,
                        "content": "test",
                        "files": [],
                        "embeds": [],
                        "username": event.sender.card or event.sender.nickname,
                        "avatar_url": f"https://q.qlogo.cn/g?b=qq&nk={event.sender.user_id}&s=100",
                        "wait": True,
                    },
                    result=type("Msg", (), {"id": 999999})(),
                )
                await create_qq_to_dc(qq_bot, event, link)

            builder = MessageBuilder()
            reply = Reply(
                time=0,
                message_type="",
                message_id=0,
                real_id=0,
                sender=Sender(user_id=12345, nickname="Alice"),
                message=QQMessage("hi"),
            )
            embed = await builder.handle_reply(reply, qq_bot, link)
            assert embed.author
            assert embed.author.name == "Alice"

            at_res = await builder.at(
                QQMessageSegment("at", {"qq": "12345", "name": "Alice"}), qq_bot, event
            )
            assert at_res.text == "@Alice "


@pytest.mark.asyncio
async def test_hide_id_dc_to_qq(app: App) -> None:
    from nonebot_plugin_dcqq_relay.config import plugin_config
    from nonebot_plugin_dcqq_relay.dc_to_qq import MessageBuilder

    async with app.test_api() as ctx:
        _, dc_bot = create_bot(ctx)
        event = guild_message_create_event()
        builder = MessageBuilder()

        with patch.object(plugin_config, "dcqq_relay_hide_id", True):
            sender_seg = await builder.build_sender(event)
            assert sender_seg.data["text"] == "Autuamn End:\n\n"

            ctx.should_call_api(
                api="get_guild_member",
                data={"guild_id": event.guild_id, "user_id": 12345},
                result=guild_member(),
            )
            mention_seg = await builder.mention_user(
                DCMessageSegment.mention_user(12345), dc_bot, event
            )
            assert mention_seg.data["text"] == "@Autuamn End"
