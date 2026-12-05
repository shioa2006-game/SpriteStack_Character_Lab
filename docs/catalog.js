"use strict";

// Classic script so the catalogue and formation preview also work from file://.
const AssetCatalog = (() => {
  const compass = ["S", "SW", "W", "NW", "N", "NE", "E", "SE"];
  const still = { id: "idle", label: "静止", state: true, sheet: "idle.png", metadata: "metadata.json" };
  const compareStill = { ...still, variants: [{ label: "比較", sheet: "idle-64.png", metadata: "idle-64.json" }] };
  const breathe = { id: "breathe", label: "待機", sheet: "breathe.png", metadata: "breathe.json", gif: "breathe.gif" };
  const walk = { id: "walk", label: "歩行", sheet: "walk.png", metadata: "walk.json" };
  const walkGif = { ...walk, gif: "walk.gif" };
  const attack = { id: "attack", label: "攻撃", sheet: "attack.png", metadata: "attack.json", gif: "attack.gif", previewLoop: true };
  const partyAttack = { ...attack, next: "breathe" };
  const turtleBoard = ["岩喰い大亀の転覆", "turtle.html"];
  const boarBoard = ["雪喰い大猪の突進と衝突", "boar.html"];
  const fieldMonster = (id, displayName, role, description, subtype = "humanoid", study = "guildward_monsters", motions) => ({
    id, name: id.toUpperCase(), displayName, role, description, type: "monster", subtype,
    projects: ["guildward"], status: "published", directory: "assets/"+id+"/", thumbnail: "idle.png",
    directions: compass, views: [{...still, gif:"idle.gif"},
      ...(motions ? [breathe,walkGif,partyAttack].map((v,i)=>({...v,label:motions[i]})) :
        subtype === "flying" ? [{...breathe,label:"滞空"},{...walkGif,label:"飛行"},{...partyAttack,label:"急襲"}] :
        [breathe, walkGif, partyAttack])],
    partyPreview: "preview.js", source: "monsters/"+id+"/build_model.py",
    records: [["原寸比較・動作・再生成", "research/"+study+"/README.md"]],
  });
  const guildNpc = (id, displayName, role, description, study = "staff", name = id.toUpperCase()) => ({
    id, name, displayName, role, description, type: "character", subtype: "npc",
    projects: ["guildward"], status: "published", directory: "assets/" + id + "/",
    thumbnail: "idle.png", directions: compass, views: [{ ...still, gif: "idle.gif" }, breathe],
    source: "characters/" + id + "/build_model.py", records: [["造形・待機・広間での検証", "research/guildhall/"+study+"/README.md"]],
  });
  const objectState = (id, label) => ({ id, label, state: true, sheet: id + ".png",
    metadata: id === "idle" ? "metadata.json" : id + ".json", gif: id + ".gif" });
  const rescueNpc = (scene, ...args) => {
    const npc = guildNpc(...args);
    return {...npc, rescueScene: scene, partyPreview: "preview.js", views: [...npc.views, walkGif],
      records: [...npc.records, ["救助歩行・接地の検証", "research/guildhall/rescue_walk/README.md"]]};
  };
  const objectMotion = (id, label, next) => ({ id, label, next, sheet: id + ".png", metadata: id + ".json", gif: id + ".gif" });
  const prop = (id, name, displayName, subtype, role, description, views, record = "research/objects01/README.md") => ({
    id, name, displayName, role, type: "object", subtype, description, status: "published",
    projects: [], candidateProjects: ["guildward"], directory: "assets/" + id + "/",
    thumbnail: "idle.png", directions: compass, views, source: "objects/" + id + "/build_model.py",
    records: [["設計と原寸検証", record], ["再生成・制作ガイド", "objects/README.md"]],
  });
  const fixture = (id, name, ja, role, description, states) =>
    prop(id,name,ja,"mechanism",role,description,states.map(([s,label])=>objectState(s,label)),"research/chapter1/README.md");
  const furnishing = (id, name, ja, role, description, states = [["idle","静止"]]) =>
    prop(id,name,ja,"interior",role,description,states.map(([s,label])=>objectState(s,label)),"research/guildhall/README.md");
  const field = (id, name, ja, subtype, role, description, views = [objectState("idle","静止")]) =>
    prop(id,name,ja,subtype,role,description,views,"research/chapter2/README.md");

  return {
    repository: "https://github.com/shioa2006-game/SpriteStack_Character_Lab/blob/main/",
    subtypes: { adventurer: "冒険者", npc: "NPC", humanoid: "人型", construct: "構造体", flying: "飛行", ooze:"粘体", spirit:"精霊", beast:"獣", cargo: "荷物", treasure: "宝物", terrain: "地形の仕掛け", mechanism: "遺跡と渡り場", interior: "ギルドの内装", landmark:"屋外の建物・目印", alpine:"第二章の仕掛け" },
    projects: [{
      id: "guildward", name: "GUILDWARD",
      description: "ONE PROMPT WORLDSから発展した、BEYOND ONE PROMPTの第2作。",
      repository: "https://github.com/shioa2006-game/ONE_PROMPT_WORLDS/tree/main/beyond2",
      party: "party.html",
      objectPreview: "object-study.html",
      fixturePreview: "chapter1.html",
      interiorPreview: "guildhall.html",
      fieldPreviews: [["屋外の道と建物","outdoor-study.html?scene=road"],["第二章の雪原と仕掛け","outdoor-study.html?scene=snow"],turtleBoard,boarBoard],
      rescuePreviews: [["ボロとダンの歩行","party.html?scene=quarry"],["ゴヘイとミツの歩行","party.html?scene=lake"],["ロウとキヌの歩行","party.html?scene=wolves"]],
      encounters: [
        {id:"frozen-lake", title:"氷の湖の粘体と水霊", members:["slime","wisp"], direction:"SE", terrain:"ice", showStill:true},
        {id:"wolf-pack", title:"雪面を走る雪狼の群れ", members:["wolf","wolf","wolf"], direction:"NW", terrain:"snow", showStill:true, spacing:24, lanes:[-3,4,0], turns:[-1,0,1]},
        {id:"quarry-enemies", title:"石切り場の岩人形と洞コウモリ", members:["gard","golem","bat"], direction:"SW", targetCellUnits:14},
        {id:"golem-pair", title:"石床・雪面の岩人形2種", members:["golem","icegolem"], direction:"SE", floors:["stone","snow"]},
        {id:"pass", title:"石床の小鬼と骨の射手", members:["gard","goblin","archer"], direction:"SW"},
        {id:"granary", title:"米倉の小鬼と盗っ人小鬼", members:["goblin","raider","goblin","raider"], direction:"W"},
        {id:"snowfield", title:"雪面の小鬼3種", members:["goblin","raider","snowgob"], direction:"SE"},
      ],
    }],
    assets: [
      ...[
        ["stone_block","石ブロック","terrain","踏み台","切石の継ぎ目が走る、1段の平天板。"],
        ["cracked_rock","ひび岩","terrain","破砕前","割れ目が側面を走る岩。2段と3段の状態を持つ。",true],
        ["rock_rubble","がれき","terrain","破砕後の足場","低い側石に囲まれた中央の踏面。1段と2段。",true],
        ["sleeping_windstone","眠る風の石","mechanism","雪原の祠","波形の刻線と苔色の基壇を持つ石。"],
        ["snowy_conifer","雪の針葉樹","landmark","雪原の目印","枝先に常緑色を残した四層の雪冠。"],
        ["field_pumpkin","畑のかぼちゃ","landmark","畑の障害物","畝のある橙色の実と曲がった茎。"],
        ["field_fence","柵","landmark","畑の境界","二本の杭に釘で留めた横桟。"],
        ["road_rock","動かせない小岩","landmark","街道の障害物","土に埋まった扁平な三つの石。"],
        ["quarry_cart","鉱石車","landmark","採石場の目印","鉄輪、帯金、青灰色の鉱石を積む小車。"],
        ["guild_desk","ギルドの執務机","interior","ドーラの机","帳面と羽根ペンを置いた引き出し付きの長机。"],
        ["guild_banner","ギルドのランク旗","interior","ランク表示","青布と金縁の吊旗。星の座標は別途提供。"],
      ].map(([id, label, subtype, role, description, high]) => ({
        ...prop(id, id.toUpperCase(), label, subtype, role, description,
          [objectState("idle", "標準"), ...(high ? [objectState("high", "高い状態")] : [])],
          "research/gw09/OBJECTS.md"),
        projects: ["guildward"], candidateProjects: [],
      })),
      {
        id: "gard", name: "GARD", displayName: "ガルド", role: "重戦士",
        type: "character", subtype: "adventurer", projects: ["guildward"],
        description: "白髭の重戦士。大盾を構え、両足で踏み込んで槌を打ち下ろす。", status: "published",
        directory: "assets/gard/", thumbnail: "idle.png", directions: compass,
        views: [still, breathe, walkGif, partyAttack],
        partyPreview: "preview.js",
        source: "characters/gard/build_model.py",
        records: [
          ["造形・歩行の検証", "research/adventurers/README.md"],
          ["攻撃の検証", "research/adventurers/ATTACKS.md"],
          ["重打撃の改修記録", "research/adventurers/gard-hammer/README.md"],
        ],
      },
      {
        id: "rico", name: "RICO", displayName: "リコ", role: "弓の斥候",
        type: "character", subtype: "adventurer", projects: ["guildward"],
        description: "フードをかぶった少年の斥候。前に伸ばした弓から一矢を放つ。", status: "published",
        directory: "assets/rico/", thumbnail: "idle.png", directions: compass,
        views: [still, breathe, walkGif, partyAttack],
        partyPreview: "preview.js",
        source: "characters/rico/build_model.py",
        records: [
          ["造形・歩行の検証", "research/adventurers/README.md"],
          ["攻撃の検証", "research/adventurers/ATTACKS.md"],
        ],
      },
      {
        id: "sena", name: "SENA", displayName: "セナ", role: "氷の術師",
        type: "character", subtype: "adventurer", projects: ["guildward"],
        description: "折れた尖り帽子と銀髪の術師。水晶の杖を掲げ、氷片を放つ。", status: "published",
        directory: "assets/sena/", thumbnail: "idle.png", directions: compass,
        views: [still, breathe, walkGif, partyAttack],
        partyPreview: "preview.js",
        source: "characters/sena/build_model.py",
        records: [
          ["造形・歩行の検証", "research/adventurers/README.md"],
          ["攻撃の検証", "research/adventurers/ATTACKS.md"],
        ],
      },
      {
        id: "tobi", name: "TOBI", displayName: "トビ", role: "発破師",
        type: "character", subtype: "adventurer", projects: ["guildward"],
        description: "紫のバンダナに真鍮のゴーグル。右手で発破玉を投げ、腰袋から次の玉を取る。", status: "published",
        directory: "assets/tobi/", thumbnail: "idle.png", directions: compass,
        views: [still, breathe, walkGif, partyAttack],
        partyPreview: "preview.js",
        source: "characters/tobi/build_model.py",
        records: [
          ["造形・投擲の検証", "research/adventurers/tobi/README.md"],
        ],
      },
      {
        id: "nagi", name: "NAGI", displayName: "ナギ", role: "風守り",
        type: "character", subtype: "adventurer", projects: ["guildward"],
        description: "北の峠にある風守りの里の少女。山吹の長羽織をまとい、左手の白い羽うちわで前方へ風を送る。",
        status: "published", directory: "assets/nagi/", thumbnail: "idle.png", directions: compass,
        views: [{ ...still, gif: "idle.gif" }, breathe, walkGif, { ...partyAttack, label: "あおぐ", comparison: "waft-west-comparison.gif" }],
        partyPreview: "preview.js", source: "characters/nagi/build_model.py",
        records: [["造形・あおぐ・雪原での検証", "research/adventurers/nagi/README.md"]],
      },
      guildNpc("mimoza", "ミモザ", "ギルドの受付", "蜂蜜色のボブに白い花。腰の前で両手を重ね、微笑んで来訪者を迎える。"),
      guildNpc("dora", "ドーラ", "ギルドマスター", "斜めに流した赤銅の短髪と右目の眼帯。左脇に革の依頼帳を抱え、腰に右手を置いて報告を聞く。"),
      guildNpc("tonbo", "トンボ", "ギルドの鍛冶屋", "胸まで垂れた黒ひげを真鍮で束ねた鍛冶屋。右手の角槌を腿の横に下げ、来訪者を見ている。"),
      guildNpc("hans", "ハンス", "畑の人", "ひらいた麦わら帽子の下で目を細め、緑の仕事着で畑からの帰りを待つ。", "residents"),
      guildNpc("kid", "ペック", "町の子", "赤い帽子をかぶり、山吹色の上着から短い手をのぞかせて大人を見上げる。", "residents", "PECK"),
      rescueNpc("quarry", "miner", "ボロ", "鉱夫代表", "丸い黄の作業帽に鉄灰色の縁。厚い前腕を下ろし、重い靴を開いて立つ。", "residents", "BORO"),
      guildNpc("elder", "ヨシノ", "川辺の村の長", "銀灰の髪をうなじに集め、紫の長衣の外へ右手の木杖をつく。", "residents", "YOSHINO"),
      guildNpc("turu", "ツル", "峠の茶屋のおかみ", "赤い手ぬぐいを後ろで結び、藍の仕事着に生成りの前掛けを重ねて客を迎える。", "residents", "TSURU"),
      rescueNpc("lake", "fisher", "ゴヘイ", "鏡の湖の漁師", "紺の広いつばの下から湖を見渡す。生成りの仕事着と茶のズボンを着たミツの父。", "chapter2_residents", "GOHEI"),
      rescueNpc("lake", "mitsu", "ミツ", "漁師の子", "父とそろいの紺の帽子をかぶり、橙の上着から顔を上げる。", "chapter2_residents"),
      guildNpc("hiba", "ヒバ", "風守りの里の長", "山吹の肩掛けを藍の長衣に重ね、右手の木杖をつくナギの祖母。", "chapter2_residents"),
      guildNpc("otane", "オタネ", "漁師の女房", "くすんだ紫の手ぬぐいに青灰の仕事着。前掛けの前で手を休め、湖から帰る家族を迎える。", "chapter2_residents"),
      guildNpc("hanzo", "ハンゾウ", "関所の番頭", "短いひげに灰褐色の合わせ上着。太い腕を下ろし、関所で旅人を待つ。", "chapter2_residents"),
      rescueNpc("quarry", "dan", "ダン", "石切り場の鉱夫", "ボロと同じ黄色い作業帽と灰色の仕事着で石切り場に立つ。", "chapter2_residents"),
      rescueNpc("wolves", "rou", "ロウ", "「灰色の狼」の頭", "肩から背に灰色の毛皮をまとい、重い革靴で雪道を踏みしめる。", "grey_wolves"),
      rescueNpc("wolves", "kinu", "キヌ", "「灰色の狼」の若手", "灰色の頭巾をかぶり、短い肩掛けと軽い旅靴で護衛の道を進む。", "grey_wolves"),
      {
        id: "maren", name: "MAREN", displayName: "マレン", role: "青髪の剣士",
        type: "character", subtype: "humanoid", projects: [],
        description: "長い青髪に丸盾と長剣。頭上で溜め、踏み込みながら低く振り抜く。", status: "published",
        directory: "assets/maren/", thumbnail: "idle.png", directions: compass,
        views: [still, walk, { ...attack, comparison: "slash-comparison.gif" }],
        source: "characters/maren/build_model.py",
        records: [
          ["造形・検証記録", "research/IMAGE_TO_CHARACTER_01.md"],
          ["攻撃の研究記録", "research/MAREN_DYNAMIC_SLASH.md"],
        ],
      },
      {
        id: "crystal_mage", name: "CRYSTAL MAGE", displayName: "水晶の魔法使い", role: "杖と魔導書",
        type: "character", subtype: "humanoid", projects: [],
        description: "マントをまとい、本を掲げて詠唱し、右手の水晶から魔法を放つ。", status: "published",
        directory: "assets/crystal_mage/", thumbnail: "idle.png", directions: compass,
        views: [compareStill, walk, { ...attack, comparison: "cast-comparison.gif" }],
        source: "characters/crystal_mage/build_model.py",
        records: [
          ["造形・検証記録", "research/IMAGE_TO_CHARACTER_02.md"],
          ["攻撃の研究記録", "research/CRYSTAL_MAGE_CAST.md"],
        ],
      },
      {
        id: "azure_ronin", name: "AZURE RONIN", displayName: "蒼の浪人", role: "スカーフの剣士",
        type: "character", subtype: "humanoid", projects: [],
        description: "スカーフとポニーテールを揺らし、肩に引いた刀で払い切る。", status: "published",
        directory: "assets/azure_ronin/", thumbnail: "idle.png", directions: compass,
        views: [compareStill, walk, { ...attack, comparison: "slash-comparison.gif" }],
        source: "characters/azure_ronin/build_model.py",
        records: [
          ["造形・検証記録", "research/IMAGE_TO_CHARACTER_03.md"],
          ["攻撃の研究記録", "research/AZURE_RONIN_QUICK_SLASH.md"],
        ],
      },
      {
        id: "fleur_knight", name: "FLEUR KNIGHT", displayName: "百合盾の騎士", role: "重装騎士",
        type: "character", subtype: "humanoid", projects: [],
        description: "銀のプレートアーマーと青い百合の大盾を身につけた騎士。", status: "published",
        directory: "assets/fleur_knight/", thumbnail: "idle.png", directions: compass,
        views: [still, walkGif, { ...attack, comparison: "slash-comparison.gif" }],
        source: "characters/fleur_knight/build_model.py",
        records: [
          ["造形・検証記録", "research/IMAGE_TO_CHARACTER_04.md"],
        ],
      },
      {
        id: "crimson_blade", name: "CRIMSON BLADE", displayName: "紅装の刀剣士", role: "刀剣士",
        type: "character", subtype: "humanoid", projects: [],
        description: "長い黒髪を束ねた剣士。低く引いた刀で斜め上へ斬り抜ける。", status: "published",
        directory: "assets/crimson_blade/", thumbnail: "idle.png", directions: compass,
        views: [still, walkGif, { ...attack, comparison: "slash-comparison.gif" }],
        source: "characters/crimson_blade/build_model.py",
        records: [
          ["造形・検証記録", "research/IMAGE_TO_CHARACTER_05.md"],
        ],
      },
      {
        id: "harabo", name: "HARABO", displayName: "ハラボー", role: "3形態の人物",
        type: "character", subtype: "humanoid", projects: [], status: "published",
        description: "灰色の上着に横一文字の口。ヅラ化では額に短い髪がそろい、キム化では前髪が斜めに流れて上着も紺色に変わる。",
        directory: "assets/harabo/", thumbnail: "idle.png", directions: compass,
        appearance: { label: "形態", standard: "ハラボー" },
        views: [{ ...still, gif: "idle.gif" }, breathe, walkGif].map(view => ({
          ...view, variants: [["ヅラ化", "wig"], ["キム化", "kim"]].map(([label, folder]) => ({
            label, sheet: folder + "/" + view.sheet, metadata: folder + "/" + view.metadata, gif: folder + "/" + view.gif,
          })),
        })),
        source: "characters/harabo/build_model.py",
        records: [["3形態の造形・配色と再生成", "research/harabo/README.md"]],
      },
      fieldMonster("goblin","小鬼","棍棒を持つ近接敵","緑の耳と短い脚。右手の棍棒を引き、一歩踏み込んで振り抜く。"),
      fieldMonster("raider","盗っ人小鬼","米倉を狙う小鬼","黄土色の肌に暗い紫の上衣。小鬼の群れに交じって米倉へ向かう。"),
      fieldMonster("snowgob","雪小鬼","雪原の小鬼","白灰色の耳、青灰色の上衣と氷色の目。雪を踏む足先は濃い灰色。"),
      fieldMonster("archer","骨の射手","高所から狙う弓手","細い肋骨と赤い眼窩。左手の弓を上げ、右手で矢を引き絞る。"),
      fieldMonster("golem","岩人形","石切り場の重打撃","肩岩に埋まった琥珀色の目。短い脚で踏ん張り、低い右拳を振り出す。","construct","quarry_monsters"),
      fieldMonster("icegolem","氷の岩人形","雪国の重打撃","青緑の稜と深い青の継ぎ目を持つ氷の体。同じ重い足取りで進む。","construct","quarry_monsters"),
      fieldMonster("bat","洞コウモリ","石切り場の飛行敵","黒紫の胴と大きな耳。赤紫の翼を畳んで急降下し、翼を開いて滞空に戻る。","flying","quarry_monsters"),
      fieldMonster("slime","粘体","氷の湖の地上敵","翡翠色の裾が地面に広がる。縁を順に寄せて這い、縮んだ胴で体当たりする。","ooze","lake_monsters",["待機","這行","体当たり"]),
      fieldMonster("wisp","水霊","氷の湖の遠距離敵","白い双眼が光る青い水の精。浮いた水流を巻き取り、正面へ水を放つ。","spirit","lake_monsters",["滞空","浮遊移動","放水"]),
      fieldMonster("wolf","雪狼","雪原の群れ","白い首毛と青灰色の背を持つ狼。対角の足で雪を蹴り、低い鼻先を伸ばして噛みつく。","beast","lake_monsters",["待機","速歩","噛みつき"]),
      {
        ...fieldMonster("boar","雪喰い大猪","第2章・第14話のボス","栗毛の肩に氷板を重ね、二本の牙を突進する列へ向ける。衝突すると四つの蹄をついたまま頭が揺れる。","beast","boar"),
        boardPreview:boarBoard,
        appearance:{label:"霜の鎧",standard:"霜あり"},
        views:[{...still,gif:"idle.gif"},breathe,walkGif,{...partyAttack,label:"牙払い"},
          objectMotion("aim","狙いを定める"),objectMotion("launch","踏み切り","sprint"),
          objectMotion("sprint","疾走"),objectMotion("brake","減速","breathe"),
          objectMotion("collide","衝突","dizzy"),objectMotion("dizzy","目回し"),
          objectMotion("recover","復帰","breathe")].map(view=>({
            ...view,variants:[{label:"霜なし",sheet:"../boarbare/"+view.sheet,
              metadata:"../boarbare/"+view.metadata,gif:"../boarbare/"+view.gif}]
          })),
      },
      {
        ...fieldMonster("turtle","岩喰い大亀","第1章・第6話のボス","岩板がかみ合う背甲と砂色の腹甲。横転すると首をひねってもがき、頬と片側の脚で体を起こす。","beast","turtle"),
        boardPreview:turtleBoard,
        views:[{...still,gif:"idle.gif"},breathe,walkGif,{...partyAttack,label:"叩きつけ"},
          {...objectMotion("flip","転覆","struggle"),previewLoop:true},objectState("overturned","転覆静止"),
          {id:"struggle",label:"もがき",sheet:"struggle.png",metadata:"struggle.json",gif:"struggle.gif"},
          {...objectMotion("right","起き上がり","breathe"),previewLoop:true}],
      },
      {
        id: "goblin_brute", name: "GOBLIN BRUTE", displayName: "ゴブリン戦士", role: "鉄帯の棍棒",
        type: "monster", subtype: "humanoid", projects: [],
        description: "大きな耳と短い脚の戦士。右肩の後ろから棍棒を振り下ろす。", status: "published",
        directory: "assets/goblin_brute/", thumbnail: "idle.png", directions: compass,
        views: [still, walkGif, { ...attack, comparison: "smash-comparison.gif" }],
        source: "characters/goblin_brute/build_model.py",
        records: [
          ["造形・検証記録", "research/IMAGE_TO_CHARACTER_06.md"],
        ],
      },
      {
        id: "skeleton_guard", name: "SKELETON GUARD", displayName: "骸骨衛兵", role: "錆剣と丸盾",
        type: "monster", subtype: "humanoid", projects: [],
        description: "象牙色の骨に青い丸盾。盾を残し、右手の錆剣を頭上から斬り下ろす。", status: "published",
        directory: "assets/skeleton_guard/", thumbnail: "idle.png", directions: compass,
        views: [still, walkGif, { ...attack, comparison: "cleave-comparison.gif" }],
        source: "characters/skeleton_guard/build_model.py",
        records: [
          ["造形・検証記録", "research/IMAGE_TO_CHARACTER_07.md"],
        ],
      },
      prop("wooden_crate", "WOODEN CRATE", "木箱", "cargo", "積み重ねる足場",
        "オークの板を斜めの桟で留めた低い荷箱。平らな天板が1段の踏み台になる。", [objectState("idle", "静止")]),
      prop("treasure_chest", "TREASURE CHEST", "宝箱", "treasure", "蝶番付きの丸蓋",
        "赤褐色の丸蓋を真鍮の帯が包む。背の蝶番で開き、空の内張りが見える。",
        [objectState("idle", "閉"), objectMotion("opening", "開ける", "open"), objectState("open", "開")]),
      prop("boulder", "BOULDER", "大岩", "terrain", "転がる岩",
        "灰紫の割れ肌に淡い鉱脈が走る。押す方向へ岩肌ごと一回転する。",
        [objectState("idle", "静止"), objectMotion("roll", "転がる")]),
      { ...prop("stone_pillar", "STONE PILLAR", "石柱", "terrain", "倒して渡る石橋",
        "浅い菱形を刻んだ三段の石柱。倒れた石材を一つずつ橋として並べられる。",
        [objectState("idle", "直立"), objectMotion("topple", "転倒", "fallen"), objectState("fallen", "横倒し"), objectState("beam", "足場 BEAM")]),
        thumbnail: "cover.png", thumbnailSingle: true },
      fixture("iron_ring","IRON RING","鉄の輪","鉤縄の接続点","壁の取付座から張り出した、鍛鉄の丸環。",[["idle","固定"]]),
      fixture("archery_target","ARCHERY TARGET","的","一度だけ動く的","朱と生成りの輪を巻いた的。命中すると盤が前に倒れる。",[["idle","使用前"],["hit","命中後"]]),
      fixture("drawbridge","DRAWBRIDGE","跳ね橋","岸を結ぶ橋板","鉄の横軸で板を支え、対岸までの一マスをつなぐ。",[["idle","上がった橋"],["lowered","下りた橋"]]),
      fixture("ruin_gate","RUIN GATE","遺跡の扉","昇降する格子門","石の案内溝に鉄格子を納めた門。格子を引き上げると中央を通れる。",[["idle","閉"],["open","開"]]),
      fixture("frost_crystal","FROST CRYSTAL","霜の水晶","霜を受けて灯る結晶","暗い石座に青い三つの結晶。凍ると稜線が淡く光る。",[["idle","消灯"],["lit","点灯"]]),
      fixture("stone_statue","STONE STATUE","石像","遺跡の守り鳥","羽を畳んだ石の梟。深い眼窩と鉤形のくちばしが参道を向く。",[["idle","直立"]]),
      furnishing("quest_board","QUEST BOARD","依頼板","依頼を読む","色と寸法の異なる紙片を鋲で留めた、自立式の掲示板。",[["idle","掲示3枚"],["notes2","2枚"],["notes4","4枚"],["notes5","5枚"],["notes6","6枚"]]),
      furnishing("reception_counter","RECEPTION COUNTER","受付カウンター","受付","帳面と呼び鈴を載せた二間の天板。係員の側には収納が開く。"),
      furnishing("display_shelf","TROPHY SHELF","飾り棚","持ち帰った品の記録","段板にカボチャ、古書、石板を置いた木の飾り棚。",[["idle","収集品の例"],["empty","空棚"]]),
      furnishing("guild_hearth","STONE HEARTH","暖炉","石組みの炉","楔石で囲った炉口の奥に薪を渡した暖炉。",[["idle","薪のみ"],["lit","火あり"]]),
      furnishing("guild_table","GUILD TABLE","テーブル","仲間の席","杯と皿を載せた丸い天板を、外へ開く四本の脚が支える。"),
      furnishing("smith_anvil","SMITH’S ANVIL","金床","鍛冶場","鉄帯で束ねた切り株に、角と広い打面を持つ金床を据えた。"),
      furnishing("cider_barrel","CIDER BARREL","樽","りんご酒の貯蔵","木の胴板を二本のたがで締め、天面に栓を打った樽。"),
      field("roadside_tree","ROADSIDE TREE","木","landmark","道端の広葉樹","根元から曲がった幹が、色の異なる葉のかたまりを支える。"),
      field("covered_wagon","COVERED WAGON","荷馬車","landmark","帰り道の目印","帆布を張った荷台。前の轅と、後ろから見える床で向きを示す。"),
      field("village_house","VILLAGE HOUSE","家","landmark","村の住まい","赤瓦の切妻、漆喰の壁、明かり窓と石敷きの戸口。"),
      field("rice_granary","RICE GRANARY","米倉","landmark","米俵の防衛","高床を支える石と木の束。前の俵が残数に応じて減る。",
        [objectState("idle","3俵"), ...[2,1,0].map(n=>objectState("sacks"+n,n+"俵"))]),
      field("snowball","SNOWBALL","雪玉","alpine","成長する雪玉の設計試作","雪の層に青い筋が走り、転がるにつれて大きくなる。",
        [objectState("idle","小"),objectMotion("roll1","小・転動"),objectState("size2","中"),objectMotion("roll2","中・転動"),objectState("size3","大"),objectMotion("roll3","大・転動"),objectState("mound","雪の山")]),
      field("hanging_icicle","HANGING ICICLE","つらら","alpine","頭上から落ちる氷","薄い氷棚の下面に、長さの違う四本の氷が下がる。",[objectState("idle","吊り下げ"),objectState("falling","落下部")]),
      field("wind_chime","WIND CHIME STONE","風鳴り石","alpine","風を受けて鳴る石の管","石の横木から四本の管が下がる。鳴動後は金色を帯びて揺れる。",[objectState("idle","未作動"),objectState("rung","作動色"),objectMotion("ringing","鳴動")]),
      field("hook_lever","HOOK LEVER","レバー","alpine","引き鉤で橋を下ろす","鋳物の支点をまたぎ、赤い取っ手が反対側へ倒れる。",[objectState("idle","操作前"),objectState("pulled","引いた後")]),
      field("ice_pillar","ICE PILLAR","氷の柱","alpine","3段の氷障害物の設計試作","平たい天面と割れ目のある氷柱。砕くと低い氷塊が残る。",[objectState("idle","直立"),objectState("broken","破砕後の氷塊")]),
      field("village_windmill","VILLAGE WINDMILL","風車","alpine","風守りの里の目印","雪をかぶった塔の正面に帆を張る。鳴った石の数で回転が速くなる。",[objectState("idle","停止"),objectMotion("turn","回転"),objectMotion("full_turn","3石・回転")]),
    ],
  };
})();
