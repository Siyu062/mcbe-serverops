import discord
from discord import app_commands
from discord.ui import Button, View
import subprocess
import psutil
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()  # .envファイルから環境変数を読み込む

# ==========================================
# 設定エリア
# ==========================================
TOKEN = os.getenv("DISCORD_BOT_TOKEN")                  # Discord Botのトークン
GUILD_ID = int(os.getenv("DISCORD_GUILD_ID"))           # ギルドID（サーバーID）
ADMIN_ROLE_ID = int(os.getenv("DISCORD_ADMIN_ROLE_ID")) # 権限持ちロールID
# ==========================================

SCRIPT_DIR = os.getenv("SCRIPT_DIR", "/home/user/MCBE/Scripts")
PROP_FILE = os.getenv("PROP_FILE", "/home/user/MCBE/minecraft/server.properties")

# ==========================================
# ボタンUI用のViewクラス
# ==========================================
class ServerControlView(View):
    """一般ユーザー向けのサーバー情報確認ボタン"""
    def __init__(self):
        super().__init__(timeout=None)  # タイムアウトなし(常時有効)

    # B. 稼働状況確認ボタン
    @discord.ui.button(label="📊 接続状況", style=discord.ButtonStyle.primary, custom_id="status_button")
    async def status_button(self, interaction: discord.Interaction, button: Button):
        await self._show_status(interaction)

    # C. Raspberry Pi 使用率確認ボタン
    @discord.ui.button(label="🖥️ サーバー使用率", style=discord.ButtonStyle.primary, custom_id="pi_stats_button")
    async def pi_stats_button(self, interaction: discord.Interaction, button: Button):
        await self._show_pi_stats(interaction)

    # D. ゲーム設定確認ボタン
    @discord.ui.button(label="⚙️ ゲーム設定", style=discord.ButtonStyle.primary, custom_id="settings_button")
    async def settings_button(self, interaction: discord.Interaction, button: Button):
        await self._show_settings(interaction)

    # F. ログ確認ボタン
    @discord.ui.button(label="📄 ログ確認", style=discord.ButtonStyle.primary, custom_id="logs_button")
    async def logs_button(self, interaction: discord.Interaction, button: Button):
        await self._show_logs(interaction)

    # B. 稼働状況を表示する処理
    async def _show_status(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        
        # プロセス確認
        is_running = False
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if proc.info['cmdline'] and 'bedrock_server' in ' '.join(proc.info['cmdline']):
                    is_running = True
                    break
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        if is_running:
            status_text = "🟢 **オンライン**"
            color = 0x2ecc71 # 緑
            
            # 簡易的な接続人数チェック (UDPポート19132への接続数をカウント)
            try:
                cmd = "netstat -uBn | grep :19132 | grep ESTABLISHED | wc -l"
                res = subprocess.check_output(cmd, shell=True)
                count = int(res.decode().strip())
                player_info = f"推定接続人数: **{count}人**" 
            except:
                player_info = "接続人数: 取得不可"
                
        else:
            status_text = "🔴 **オフライン**"
            color = 0xe74c3c # 赤
            player_info = "サーバーは停止しています"

        embed = discord.Embed(title="Minecraft Server Status", description=status_text, color=color)
        embed.add_field(name="接続状況", value=player_info)
        await interaction.followup.send(embed=embed, ephemeral=True)

    # C. Raspberry Pi 使用率を表示する処理
    async def _show_pi_stats(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        
        # CPU温度取得
        try:
            with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
                temp = int(f.read()) / 1000
                temp_str = f"{temp:.1f}°C"
        except:
            temp_str = "取得不可"

        # CPU使用率
        cpu_usage = psutil.cpu_percent(interval=None)
        
        # メモリ
        mem = psutil.virtual_memory()
        mem_total = f"{mem.total / (1024**3):.1f}GB"
        mem_used = f"{mem.used / (1024**3):.1f}GB"
        mem_percent = mem.percent

        # ディスク容量
        disk = psutil.disk_usage('/')
        disk_total = f"{disk.total / (1024**3):.1f}GB"
        disk_free = f"{disk.free / (1024**3):.1f}GB"

        embed = discord.Embed(title="Raspberry Pi Monitor", color=0x3498db)
        embed.add_field(name="🌡️ CPU温度", value=f"`{temp_str}`", inline=True)
        embed.add_field(name="🧠 CPU使用率", value=f"`{cpu_usage}%`", inline=True)
        embed.add_field(name="💾 RAM使用率", value=f"`{mem_used} / {mem_total} ({mem_percent}%)`", inline=False)
        embed.add_field(name="💿 ディスク空き", value=f"`{disk_free} / {disk_total}`", inline=False)
        
        await interaction.followup.send(embed=embed, ephemeral=True)

    # D. ゲーム設定を表示する処理
    async def _show_settings(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        
        if not os.path.exists(PROP_FILE):
            await interaction.followup.send("⚠️ server.properties が見つかりません", ephemeral=True)
            return

        labels = {
            "server-name": "サーバー名",
            "gamemode": "ゲームモード",
            "difficulty": "難易度",
            "level-name": "ワールド名",
            "view-distance": "描画距離",
            "tick-distance": "演算距離",
            "max-players": "最大人数",
            "allow-cheats": "チート",
            "white-list": "ホワイトリスト",
            "server-port": "ポート番号"
        }
        
        content = ""
        with open(PROP_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    key, val = line.split("=", 1)
                    if key in labels:
                        content += f"**{labels[key]}**: `{val}`\n"
        
        embed = discord.Embed(title="現在のゲーム設定", description=content, color=0xf1c40f)
        await interaction.followup.send(embed=embed, ephemeral=True)

    # F. ログを表示する処理
    async def _show_logs(self, interaction: discord.Interaction, lines: int = 15):
        await interaction.response.defer(ephemeral=True)
        
        log_file = "/home/user/MCBE/minecraft/logs/latest.log"
        
        if not os.path.exists(log_file):
            await interaction.followup.send("⚠️ ログファイルが見つかりません", ephemeral=True)
            return

        try:
            res = subprocess.check_output(f"tail -n {lines} {log_file}", shell=True)
            log_text = res.decode('utf-8', errors='ignore')
            
            # Discordの文字数制限(2000文字)対策
            if len(log_text) > 1900:
                log_text = log_text[-1900:]
                log_text = f"...(長すぎるため省略)\n{log_text}"
                
            await interaction.followup.send(f"📄 **直近のログ({lines}行)**\n```\n{log_text}\n```", ephemeral=True)
            
        except Exception as e:
            await interaction.followup.send(f"⚠️ ログ取得失敗: {e}", ephemeral=True)


# クライアントのセットアップ
class MyClient(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        if GUILD_ID:
            guild = discord.Object(id=GUILD_ID)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

client = MyClient()

@client.event
async def on_ready():
    print(f'Logged in as {client.user} (ID: {client.user.id})')
    print('------')

# ---------------------------------------------------
# ★ ボタンパネル表示コマンド (/panel)
# ---------------------------------------------------
@client.tree.command(name="panel", description="サーバー確認ボタンパネルを表示")
async def panel(interaction: discord.Interaction):
    """一般ユーザーが使えるボタン式コントロールパネルを表示"""
    embed = discord.Embed(
        title="🎮 Minecraft Server コントロールパネル",
        description="下のボタンを押してサーバー情報を確認できます\n(ボタンを押した人だけに結果が表示されます)",
        color=0x9b59b6
    )
    view = ServerControlView()
    await interaction.response.send_message(embed=embed, view=view)

# ---------------------------------------------------
# A. Gitの手動プッシュ (/backup) - 管理者用
# ---------------------------------------------------
@client.tree.command(name="backup", description="🔑 手動でバックアップ(Git Push)を実行します")
@app_commands.describe(memo="バックアップのメモ")
@app_commands.checks.has_role(ADMIN_ROLE_ID)
async def backup(interaction: discord.Interaction, memo: str = "Discordからの手動実行"):
    await interaction.response.defer() # 処理中マークを出す
    
    try:
        # backup_manual.sh を呼び出す
        cmd = f"{SCRIPT_DIR}/backup_manual.sh"
        # 非同期でシェルスクリプトを実行
        proc = await asyncio.create_subprocess_exec(
            cmd, memo,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()
        
        if proc.returncode == 0:
            await interaction.followup.send(f"✅ **バックアップ完了**\nメモ: {memo}")
        else:
            await interaction.followup.send(f"⚠️ **バックアップ失敗**\nエラーログ:\n```\n{stderr.decode()}\n```")
            
    except Exception as e:
        await interaction.followup.send(f"⚠️ エラーが発生しました: {str(e)}")

# ---------------------------------------------------
# B. 稼働状況 (/status) - スラッシュコマンド版
# ---------------------------------------------------
@client.tree.command(name="status", description="サーバーの参加人数と稼働状況を確認します ※コマンド実行者だけに表示")
async def status(interaction: discord.Interaction):
    """スラッシュコマンド版 - ボタンと同じ機能"""
    # プロセス確認
    is_running = False
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['cmdline'] and 'bedrock_server' in ' '.join(proc.info['cmdline']):
                is_running = True
                break
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    if is_running:
        status_text = "🟢 **オンライン**"
        color = 0x2ecc71 # 緑
        
        # 簡易的な接続人数チェック (UDPポート19132への接続数をカウント)
        try:
            # netstatを使って確立された接続数を数える
            cmd = "netstat -aun | grep :19132 | grep -v '0.0.0.0:*' | wc -l"
            res = subprocess.check_output(cmd, shell=True)
            count = int(res.decode().strip())
            # サーバー自身やBotの通信が含まれる誤差を考慮(マイナス補正は環境による)
            player_info = f"推定接続人数: **{count}人**" 
        except:
            player_info = "接続人数: 取得不可"
            
    else:
        status_text = "🔴 **オフライン**"
        color = 0xe74c3c # 赤
        player_info = "サーバーは停止しています"

    embed = discord.Embed(title="Minecraft Server Status", description=status_text, color=color)
    embed.add_field(name="接続状況", value=player_info)
    await interaction.response.send_message(embed=embed, ephemeral=True)

# ---------------------------------------------------
# C. Raspberry Pi 使用率 (/pi_stats) - スラッシュコマンド版
# ---------------------------------------------------
@client.tree.command(name="pi_stats", description="サーバー(Raspberry Pi 4B)のCPU・メモリ・温度を確認します ※コマンド実行者だけに表示")
async def pi_stats(interaction: discord.Interaction):
    """スラッシュコマンド版 - ボタンと同じ機能"""
    # CPU温度取得
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
            temp = int(f.read()) / 1000
            temp_str = f"{temp:.1f}°C"
    except:
        temp_str = "取得不可"

    # CPU使用率
    cpu_usage = psutil.cpu_percent(interval=None)
    
    # メモリ
    mem = psutil.virtual_memory()
    mem_total = f"{mem.total / (1024**3):.1f}GB"
    mem_used = f"{mem.used / (1024**3):.1f}GB"
    mem_percent = mem.percent

    # ディスク容量
    disk = psutil.disk_usage('/')
    disk_total = f"{disk.total / (1024**3):.1f}GB"
    disk_free = f"{disk.free / (1024**3):.1f}GB"

    embed = discord.Embed(title="Raspberry Pi Monitor", color=0x3498db)
    embed.add_field(name="🌡️ CPU温度", value=f"`{temp_str}`", inline=True)
    embed.add_field(name="🧠 CPU使用率", value=f"`{cpu_usage}%`", inline=True)
    embed.add_field(name="💾 RAM使用率", value=f"`{mem_used} / {mem_total} ({mem_percent}%)`", inline=False)
    embed.add_field(name="💿 ディスク空き", value=f"`{disk_free} / {disk_total}`", inline=False)
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

# ---------------------------------------------------
# D. ゲーム設定 (/settings) - スラッシュコマンド版
# ---------------------------------------------------
@client.tree.command(name="settings", description="現在のサーバーワールド設定を表示します ※コマンド実行者だけに表示")
async def settings(interaction: discord.Interaction):
    """スラッシュコマンド版 - ボタンと同じ機能"""
    if not os.path.exists(PROP_FILE):
        await interaction.response.send_message("⚠️ server.properties が見つかりません", ephemeral=True)
        return

    labels = {
        "server-name": "サーバー名",
        "gamemode": "ゲームモード",
        "difficulty": "難易度",
        "level-name": "ワールド名",
        "view-distance": "描画距離",
        "tick-distance": "演算距離",
        "max-players": "最大人数",
        "allow-cheats": "チート",
        "white-list": "ホワイトリスト",
        "server-port": "ポート番号"
    }
    
    content = ""
    with open(PROP_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                key, val = line.split("=", 1)
                if key in labels:
                    content += f"**{labels[key]}**: `{val}`\n"
    
    embed = discord.Embed(title="現在のゲーム設定", description=content, color=0xf1c40f)
    await interaction.response.send_message(embed=embed, ephemeral=True)

# ---------------------------------------------------
# E. コンソールコマンド送信 (/cmd) - 管理者用
# ---------------------------------------------------
@client.tree.command(name="cmd", description="🔑 サーバーにコマンド(/cmd)を送信")
@app_commands.describe(command="実行したいコマンド(/は不要)例: /cmd time set day")
@app_commands.checks.has_role(ADMIN_ROLE_ID)
async def cmd(interaction: discord.Interaction, command: str):
    await interaction.response.defer()

    try:
        # screenセッション(mcbe)にコマンドを送り込む
        # -X stuff "コマンド\n" でエンターキーまで押したことになる
        full_cmd = f'screen -S mcbe -p 0 -X stuff "{command}\\n"'
        subprocess.run(full_cmd, shell=True, check=True)
        
        await interaction.followup.send(f"✅ コマンドを送信しました: `{command}`")
    except Exception as e:
        await interaction.followup.send(f"⚠️ 送信失敗: {e}")

# ---------------------------------------------------
# F. ログ確認 (/logs) - スラッシュコマンド版
# ---------------------------------------------------
@client.tree.command(name="logs", description="直近のサーバーログを取得します ※コマンド実行者だけに表示")
@app_commands.describe(lines="取得する行数(1〜50、デフォルト15)")
async def logs(interaction: discord.Interaction, lines: app_commands.Range[int, 1, 100] = 15):
    """スラッシュコマンド版 - ボタンと同じ機能(行数指定可能)"""
    # 自分だけに表示
    await interaction.response.defer(ephemeral=True)
    
    log_file = "/home/user/MCBE/minecraft/logs/latest.log"
    
    if not os.path.exists(log_file):
        await interaction.followup.send("⚠️ ログファイルが見つかりません")
        return

    try:
        # 指定された行数(lines)でtailコマンドを実行
        # 文字コードエラー対策で errors='ignore' を追加
        res = subprocess.check_output(f"tail -n {lines} {log_file}", shell=True)
        log_text = res.decode('utf-8', errors='ignore')
        
        # Discordの文字数制限(2000文字)対策
        # どんなに行数を指定しても、2000文字を超えると送信エラーになるためカットする
        if len(log_text) > 1900:
            log_text = log_text[-1900:] # 後ろから1900文字分だけ取得
            log_text = f"...(長すぎるため省略)\n{log_text}"
            
        await interaction.followup.send(f"📄 **直近のログ({lines}行)**\n```\n{log_text}\n```")
        
    except Exception as e:
        await interaction.followup.send(f"⚠️ ログ取得失敗: {e}")

# ---------------------------------------------------
# G. サーバー再起動 (/restart) - 管理者用
# ---------------------------------------------------
@client.tree.command(name="restart", description="🔑 サーバー再起動")
@app_commands.checks.has_role(ADMIN_ROLE_ID)
async def restart(interaction: discord.Interaction):
    await interaction.response.defer()
    
    try:
        # 1. サーバーに停止命令を送る
        subprocess.run('screen -S mcbe -p 0 -X stuff "stop\\n"', shell=True)
        await interaction.followup.send("🔄 停止コマンドを送信しました。10秒待機して再起動します...")
        
        # 10秒待つ(安全のため)
        await asyncio.sleep(10)
        
        # 2. 念のためプロセスを完全終了(ゾンビ退治)
        subprocess.run("sudo killall bedrock_server", shell=True, stderr=subprocess.DEVNULL)
        
        # 3. サーバー再起動(screenを作り直す)
        # ※ screen -d -m で「最初から裏で起動」モードにする
        start_script = "/home/user/MCBE/Scripts/start_mc.sh"
        subprocess.run(f"screen -dmS mcbe {start_script}", shell=True)
        
        await interaction.followup.send("✅ 再起動コマンドを実行しました。数分後に `/status` で確認してください。")
        
    except Exception as e:
        await interaction.followup.send(f"⚠️ 再起動に失敗しました: {e}")

# ---------------------------------------------------
# ★ エラー処理(権限がない人が触った時のメッセージ)
# ---------------------------------------------------
# これがないと「権限がありません」と言わずに無視してしまうので重要です
async def on_tree_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingRole):
        await interaction.response.send_message("⛔ **権限がありません！**\nこのコマンドを実行するには管理者ロールが必要です。", ephemeral=True)
    else:
        await interaction.response.send_message(f"⚠️ エラーが発生しました: {error}", ephemeral=True)

# エラー処理を登録
client.tree.on_error = on_tree_error

# 実行
client.run(TOKEN)
