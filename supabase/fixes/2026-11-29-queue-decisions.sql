-- התור של האוסף, 29.11.2026: הקורסים החדשים מהריצה המלאה של 20.11 (גל: "כן, תתחיל במיון", ההחלטה 7 ב-docs/decisions/2026-11-29-direction.md).
-- אותם כללים כמו ב-2026-11-17-queue-decisions.sql. אישור 217, דחייה 23 (כולל כפילויות), ונשארים לגל 76. 14 עוברים תחום.
-- שינויים בקורסים קיימים לא נוגעים כאן: הם נשארים לגל.
begin;
create temporary table approve_q (qid bigint primary key) on commit drop;
insert into approve_q values (108), (253), (304), (714), (862), (863), (864), (865), (866), (867), (868), (869), (870), (871), (872), (873), (874), (875), (887), (888), (1079), (1081), (1082), (1083), (1103), (1105), (1107), (1109), (1174), (1184), (1185), (1186), (1187), (1188), (1189), (1199), (1200), (1201), (1202), (1203), (1234), (1235), (1236), (1237), (1238), (1239), (1240), (1241), (1243), (1244), (1245), (1246), (1247), (1248), (1249), (1250), (1251), (1252), (1253), (1254), (1255), (1256), (1258), (1259), (1260), (1261), (1262), (1263), (1274), (1275), (1276), (1277), (1278), (1279), (1289), (1290), (1291), (1292), (1293), (1294), (1358), (1360), (1450), (1559), (1560), (1600), (1625), (1626), (1627), (1628), (1630), (1632), (1634), (1635), (1636), (1637), (1638), (1640), (1641), (1642), (1643), (1646), (1647), (1648), (1649), (1650), (1651), (1652), (1653), (1654), (1655), (1656), (1657), (1658), (1659), (1660), (1661), (1662), (1663), (1664), (1694), (1695), (1696), (1697), (1698), (1699), (1700), (1701), (1702), (1703), (1704), (1705), (1706), (1707), (1708), (1709), (1710), (1711), (1712), (1713), (1714), (1715), (1716), (1717), (1718), (1719), (1720), (1721), (1722), (1723), (1724), (1725), (1726), (1727), (1728), (1729), (1730), (1731), (1732), (1733), (1734), (1735), (1736), (1737), (1738), (1739), (1740), (1741), (1742), (1743), (1744), (1745), (1746), (1750), (1752), (1753), (1754), (1755), (1756), (1757), (1758), (1759), (1760), (1761), (1762), (1764), (1765), (1766), (1767), (1770), (1771), (1772), (1773), (1774), (1775), (1776), (1777), (1778), (1779), (1780), (1781), (1782), (1783), (1785), (1786), (1788), (1789), (1790), (1791), (1792), (1793), (1795), (1796), (1839), (1840), (1841), (1843);
create temporary table reject_q (qid bigint primary key) on commit drop;
insert into reject_q values (105), (246), (749), (1104), (1106), (1280), (1281), (1282), (1283), (1359), (1618), (1629), (1631), (1633), (1639), (1747), (1748), (1749), (1768), (1769), (1784), (1787), (1794);
create temporary table move_q (qid bigint primary key, target text not null) on commit drop;
insert into move_q values (872, 'programming'), (1240, 'cyber'), (1258, 'cyber'), (1650, 'data-analysis'), (1709, 'ai-at-work'), (1715, 'digital-marketing'), (1717, 'programming'), (1718, 'cyber'), (1755, 'digital-marketing'), (1760, 'digital-marketing'), (1761, 'data-analysis'), (1764, 'cyber'), (1766, 'programming'), (1841, 'ai-no-code');
do $$
declare v_admin uuid := (select a.user_id from public.admins a order by a.added_at limit 1); v_q bigint; n integer;
begin
  if v_admin is null then raise exception 'no admin'; end if;
  select count(*) into n from (select qid from approve_q union all select qid from reject_q) x
  where not exists (select 1 from public.course_change_queue q join public.courses c on c.id = q.course_id
                    where q.id = x.qid and q.status = 'pending' and q.kind = 'new_course' and c.status = 'draft');
  if n > 0 then raise exception '% queue items are no longer pending drafts', n; end if;
  if exists (select 1 from move_q m left join public.categories t on t.slug = m.target and t.replaced_by = '{}' where t.id is null) then raise exception 'unknown target category'; end if;
  update public.courses c set category_id = t.id from move_q m join public.course_change_queue q on q.id = m.qid join public.categories t on t.slug = m.target where c.id = q.course_id and c.status = 'draft';
  for v_q in select qid from approve_q order by qid loop perform public.approve_course_change(v_q, v_admin); end loop;
  for v_q in select qid from reject_q order by qid loop perform public.reject_course_change(v_q, v_admin); end loop;
  select count(*) into n from public.courses c join public.categories cat on cat.id = c.category_id where c.status <> 'draft' and cat.replaced_by <> '{}';
  if n > 1 then raise exception '% live courses in a retired category', n; end if;
end $$;
commit;
