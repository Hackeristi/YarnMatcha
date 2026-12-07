CREATE TABLE IF NOT EXISTS "yarn_weight" (
	"id" INTEGER NOT NULL,
	"name" VARCHAR NOT NULL,
	"meters_from" INTEGER NOT NULL,
	"meters_to" INTEGER,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "yarn" (
	"id" INTEGER NOT NULL,
	"name" VARCHAR NOT NULL,
	"brand" VARCHAR NOT NULL,
	"id_yarn_weight" INTEGER NOT NULL,
	"yardage_m" INTEGER NOT NULL,
	"weight_g" INTEGER NOT NULL,
	"price_per_skein" REAL NOT NULL,
	"machine_wash" BOOLEAN NOT NULL,
	"gauge" VARCHAR,
	"link" VARCHAR,
	"structure" VARCHAR,
	PRIMARY KEY("id"),
	FOREIGN KEY ("id_yarn_weight") REFERENCES "yarn_weight"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "fiber" (
	"id" INTEGER NOT NULL,
	"name" VARCHAR NOT NULL,
	"vegan" BOOLEAN NOT NULL,
	"sensitive_skin" BOOLEAN NOT NULL,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "composition" (
	"id_yarn" INTEGER NOT NULL,
	"id_fiber" INTEGER NOT NULL,
	"percentage" INTEGER NOT NULL,
	PRIMARY KEY("id_yarn", "id_fiber"),
	FOREIGN KEY ("id_yarn") REFERENCES "yarn"("id")
	ON UPDATE NO ACTION ON DELETE CASCADE,
	FOREIGN KEY ("id_fiber") REFERENCES "fiber"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "season" (
	"id" INTEGER NOT NULL,
	"name" VARCHAR NOT NULL,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "season_fiber" (
	"id_fiber" INTEGER NOT NULL,
	"id_season" INTEGER NOT NULL,
	PRIMARY KEY("id_fiber", "id_season"),
	FOREIGN KEY ("id_fiber") REFERENCES "fiber"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("id_season") REFERENCES "season"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "technique" (
	"id" INTEGER NOT NULL,
	"name" VARCHAR NOT NULL,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "technique_weight" (
	"id_weight" INTEGER NOT NULL,
	"id_technique" INTEGER NOT NULL,
	"mm_from" REAL NOT NULL,
	"mm_to" REAL,
	PRIMARY KEY("id_weight", "id_technique"),
	FOREIGN KEY ("id_weight") REFERENCES "yarn_weight"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("id_technique") REFERENCES "technique"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "project_type" (
	"id" INTEGER NOT NULL,
	"name" VARCHAR NOT NULL,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "skill_level" (
	"id" INTEGER NOT NULL,
	"level" VARCHAR,
	PRIMARY KEY("id")
);
