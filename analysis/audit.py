"""Full column and key checks, cohort construction and design-period screens."""

import numpy as np
import pandas as pd
from core import CACHE, OUT, RAW, db, pregame


def audit(c):
    frames = []
    for f in sorted(RAW.glob("*.parquet")):
        cols = c.sql("from " + f.stem + " limit 0")
        names = cols.columns
        counts = c.sql(
            "select count(*),"
            + ",".join('count("' + n + '")' for n in names)
            + " from "
            + f.stem
        ).fetchone()
        frames += [
            (f.stem, n, str(t), counts[0], counts[0] - k)
            for n, t, k in zip(names, cols.types, counts[1:])
        ]
    pd.DataFrame(frames, columns=["table", "field", "type", "rows", "nulls"]).to_csv(
        OUT / "fields.csv", index=False
    )
    for name, sql in {
        "seasons": """with gg as (select season,count(*) schedule,count(distinct game_id) games,count(home_linescores) line_scores from games group by 1),
        v as (select season,count(*) usable from clean group by 1),
        p as (select season,count(*) events,count(distinct game_id) pbp_games,count(*)-count(distinct (game_id,game_play_number)) pbp_key_excess,
        count(coordinate_x) has_x,count(*) filter(type_text ilike '%sub%') substitutions from play_by_play group by 1),
        t as (select season,count(*) team_rows,count(distinct game_id) team_games,count(*)-count(distinct (game_id,team_id)) team_key_excess,
        count(*) filter(team_score<>2*field_goals_made+three_point_field_goals_made+free_throws_made) inconsistent_points from team_box group by 1),
        b as (select season,count(*) player_rows,count(distinct game_id) player_games,count(*)-count(distinct (game_id,team_id,athlete_id)) player_key_excess,
        count(*)-count(minutes) null_minutes from game_box group by 1)
        select * from gg join v using(season) join p using(season) join t using(season) join b using(season) order by 1""",
        "polls": "select season_year,name,date,count(*) n from rankings group by all order by 2",
        "statuses": """select status_type_name,count(*) n,count(*) filter(home_score=away_score) tied,
        count(*) filter(home_score<=0 or away_score<=0) nonpositive from games group by 1 order by 1""",
        "links": " union all ".join(
            f"select '{t}' source_table,count(distinct p.game_id) games,count(distinct p.game_id) filter(g.game_id is null) orphans from {t} p left join games g using(game_id,season)"
            for t in ["play_by_play", "game_box", "team_box"]
        ),
    }.items():
        c.sql(sql).df().to_csv(OUT / (name + ".csv"), index=False)


def extract(c):
    # Within a game use game_play_number, never the float-valued event id or physical row order.
    checks = [600, 540, 480, 420, 360, 300, 240, 180, 120, 60]
    snapshots = ", ".join(
        f"arg_max(s-t,i) filter(where q=3 or (q=4 and sec>={k})) m{k}"
        if k < 600
        else "arg_max(s-t,i) filter(where q=3) m600"
        for k in checks
    )
    c.execute(f"""create temp table snap as
      with p as (select game_id,game_play_number i,period_number q,home_score s,away_score t,
        clock_minutes::int*60+clock_seconds::int sec,home_team_id ph,away_team_id pa
        from play_by_play where season between 2020 and 2026 and period_number>=3),
      d as (select *,lag(sec) over w prev,lag(q) over w pq,s-lag(s) over w ds,t-lag(t) over w dt from p
      window w as (partition by game_id order by i))
      select game_id, min(ph) ph,max(ph) ph2,min(pa) pa,max(pa) pa2,
        count(*) filter(q=3) n3,count(*) filter(q=4) n4,
        count(*) filter(q=4 and sec>=300) early_events,min(sec) filter(q=4 and sec>=300) last_early,
        count(*) filter((q=3 or (q=4 and sec>=300)) and (sec is null or sec not between 0 and 600 or s is null or t is null
          or (pq=q and prev<sec) or pq>q or ds not between 0 and 3 or dt not between 0 and 3 or (ds>0 and dt>0))) early_bad,
        max(i) filter(q=4 and sec>=300) at5,min(i) filter(q=4 and sec<300) after5,
        min(sec) filter(q=3) end3, max(sec) filter(q=4) start4,min(sec) filter(q=4) end4,
        count(*) filter(q<=4 and (sec is null or sec not between 0 and 600 or s is null or t is null
          or (pq=q and prev<sec) or pq>q)) clock_bad,
        count(*) filter(q<=4 and (ds not between 0 and 3 or dt not between 0 and 3 or (ds>0 and dt>0))) jumps,
        arg_max(s,i) fs,arg_max(t,i) ft,arg_max(s,i) filter(q=3) s3,arg_max(t,i) filter(q=3) t3,
        arg_max(s,i) filter(q=4 and sec>=300) s5,arg_max(t,i) filter(q=4 and sec>=300) t5,
        {snapshots} from d group by 1""")
    df = c.sql("""select g.game_id,g.season, p.* exclude(game_id),
      coalesce(ph=h and ph2=h and pa=a and pa2=a and n3>=25 and end3<=45 and start4>=555 and
        early_events>=12 and last_early<=345 and early_bad=0 and (after5 is null or at5<after5),false) prefix_ok,
      case when p.game_id is null then '1 missing late feed'
       when ph<>h or ph2<>h or pa<>a or pa2<>a then '2 ids'
       when n3<25 or n4<25 or end3>45 or start4<555 or end4>45 then '3 thin or incomplete'
       when clock_bad>0 then '4 clock or missing'
       when jumps>0 then '5 score jump'
       when fs<>hs or ft<>aws then '6 final mismatch'
       else '7 eligible' end reason
       from clean g left join snap p using(game_id) where g.season>=2020 order by game_id""").df()
    print(pd.crosstab(df.season, df.reason).to_string(), flush=True)
    pd.crosstab(df.season, df.reason).to_csv(OUT / "flow.csv")
    df.to_parquet(CACHE / "snap.parquet", index=False)
    # Only for validation. Recent line scores are unavailable in older seasons.
    chk = c.sql(
        "select game_id,home_linescores,away_linescores from games where home_linescores is not null and away_linescores is not null"
    ).df()
    import re

    def through_three(x):
        vals = re.findall(r"""['"]value['"]:\s*([\d.]+)""", x)
        return sum(map(float, vals[:3])) if len(vals) >= 4 else np.nan

    chk["ls_h"] = chk.home_linescores.map(through_three)
    chk["ls_a"] = chk.away_linescores.map(through_three)
    chk = chk.dropna()
    chk = df.query("prefix_ok").merge(chk)
    chk["mismatch"] = (chk.s3 != chk.ls_h) | (chk.t3 != chk.ls_a)
    chk.groupby("season").mismatch.agg(["size", "sum"]).to_csv(
        OUT / "q3_validation.csv"
    )


def screen(c):
    g = pregame(c)
    g.to_parquet(CACHE / "ratings.parquet", index=False)
    g = g.query("2020<=season<=2023").copy()
    g["close"] = (g.hs - g.aws).abs() <= 5
    g["gap_bin"] = pd.cut(g.gap, [-np.inf, -200, -80, 80, 200, np.inf])
    g["rest"] = np.sign(g.dh - g.da)
    g.groupby("season").close.agg(["size", "mean"]).to_csv(OUT / "parity.csv")
    g.groupby(["venue", "gap_bin"]).y.agg(["size", "mean"]).to_csv(OUT / "strength.csv")
    g.query("dh>=1 and da>=1 and dh<=10 and da<=10").groupby(["venue", "rest"]).y.agg(
        ["size", "mean"]
    ).to_csv(OUT / "rest.csv")
    # Descriptive screen of three-point reliance vs opponent reliance, based on prior games.
    c.register("dev", g[["game_id", "y", "pregame", "h", "a", "hs", "aws"]])
    a = c.sql("""with z as (select game_id,team_id,avg(three_point_field_goals_attempted/field_goals_attempted)
        over w rate, count(*) over w n from team_box where season between 2020 and 2023 and field_goals_attempted>0
        window w as (partition by season,team_id order by game_date range between unbounded preceding and interval 1 day preceding))
        select d.y,d.pregame,x.rate rh,z.rate ra from dev d join z x on d.game_id=x.game_id and d.h=x.team_id
        join z on z.game_id=d.game_id and d.a=z.team_id where x.n>=5 and z.n>=5""").df()
    a["residual"] = a.y - a.pregame
    a.groupby([a.rh.ge(0.35), a.ra.ge(0.35)]).residual.agg(["size", "mean"]).to_csv(
        OUT / "style.csv"
    )
    b = c.sql("""select game_id,team_id,max(points)/max(team_score) star_share,sum(points) total,
        max(team_score) points_scored,sum(assists) ast from game_box where season between 2020 and 2023
        group by 1,2 having total=points_scored and total>=1""").df()
    b.groupby(pd.cut(b.star_share, [0, 0.2, 0.3, 0.4, 1])).ast.agg(
        ["size", "mean"]
    ).to_csv(OUT / "star.csv")
    z = c.sql("""select b.game_id,field_goals_made+0.5*three_point_field_goals_made ef,
        ef/field_goals_attempted efg, offensive_rebounds oreb,field_goals_attempted fga,team_score pts,
        d.y,team_id=h home from team_box b join dev d using(game_id)
        where field_goals_attempted>0 and team_score=if(team_id=h,hs,aws)""").df()
    z = z[z.home].merge(z[~z.home], on="game_id", suffixes=("h", "a"))
    z["lower_efg_won"] = (z.efgh > z.efga) != z.yh
    z["extra_attempts"] = np.sign(z.efgh - z.efga) * (z.fgaa - z.fgah)
    z[z.efgh != z.efga].groupby(z.extra_attempts.ge(5)).lower_efg_won.agg(
        ["size", "mean"]
    ).to_csv(OUT / "volume.csv")
    e = g.merge(pd.read_parquet(CACHE / "snap.parquet").query("prefix_ok"))
    e["win"] = (e.m300 > 0) == e.y
    e.query("m300!=0").groupby(pd.cut(e.m300.abs(), [0, 3, 6, 10, 200])).win.agg(
        ["size", "mean"]
    ).to_csv(OUT / "clutch.csv")


if __name__ == "__main__":
    c = db()
    audit(c)
    extract(c)
    screen(c)
