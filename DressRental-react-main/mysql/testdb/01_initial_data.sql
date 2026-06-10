# ************************************************************
# Sequel Pro SQL dump
# Version 4541
#
# http://www.sequelpro.com/
# https://github.com/sequelpro/sequelpro
#
# Host: 127.0.0.1 (MySQL 5.6.48)
# Database: DressRental
# Generation Time: 2020-06-10 00:54:02 +0000
# ************************************************************


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;


# Dump of table ALUGUEL
# ------------------------------------------------------------

DROP TABLE IF EXISTS `ALUGUEL`;

CREATE TABLE `ALUGUEL` (
  `ID` bigint(20) NOT NULL,
  `STATUS` varchar(255) DEFAULT NULL,
  `ID_PESSOA` bigint(20) NOT NULL,
  `ID_VENDEDORA` bigint(20) NOT NULL,
  `DATA_RETIRADA` datetime DEFAULT NULL,
  `DATA_DEVOLUCAO` datetime DEFAULT NULL,
  `DATA_RESERVA` datetime DEFAULT NULL,
  `TIPO_EVENTO` varchar(255) DEFAULT NULL,
  `PAPEL_EVENTO` varchar(255) DEFAULT NULL,
  `DATA_EVENTO` datetime DEFAULT NULL,
  `LOCAL_EVENTO` varchar(255) DEFAULT NULL,
  `E_CIDADE` varchar(255) DEFAULT NULL,
  `E_UF` varchar(255) DEFAULT NULL,
  `OBSERVACAO` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`ID`),
  KEY `FKF4F4B69F234E52D1` (`ID_PESSOA`),
  KEY `FKALUGUELVENDEDORA1` (`ID_VENDEDORA`),
  CONSTRAINT `FKALUGUELVENDEDORA1` FOREIGN KEY (`ID_VENDEDORA`) REFERENCES `Vendedora` (`ID`),
  CONSTRAINT `FKF4F4B69F234E52D1` FOREIGN KEY (`ID_PESSOA`) REFERENCES `CLIENTE` (`ID_PESSOA`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `ALUGUEL` WRITE;
/*!40000 ALTER TABLE `ALUGUEL` DISABLE KEYS */;

INSERT INTO `ALUGUEL` (`ID`, `STATUS`, `ID_PESSOA`, `ID_VENDEDORA`, `DATA_RETIRADA`, `DATA_DEVOLUCAO`, `DATA_RESERVA`, `TIPO_EVENTO`, `PAPEL_EVENTO`, `DATA_EVENTO`, `LOCAL_EVENTO`, `E_CIDADE`, `E_UF`, `OBSERVACAO`)
VALUES
	(1,'FINALIZADO',2,1,'2015-09-28 00:00:00','2015-10-02 00:00:00','2015-09-26 00:00:00',NULL,NULL,NULL,'','','ES',''),
	(9,'FINALIZADO',2,1,'2015-09-07 00:00:00','2015-09-12 00:00:00','2015-09-26 00:00:00',NULL,NULL,NULL,'','','ES',''),
	(10,'CANCELADO',2,1,'2016-02-23 00:00:00','2016-02-25 00:00:00','2016-02-22 00:00:00',NULL,NULL,NULL,'','','ES',''),
	(12,'ANDAMENTO',2,3,'2018-05-02 00:00:00','2018-05-03 00:00:00','2018-05-02 00:00:00',NULL,NULL,NULL,'','','ES',''),
	(13,'RESERVA',2,1,'2019-02-06 00:00:00','2019-02-07 00:00:00','2019-02-06 00:00:00',NULL,NULL,NULL,'','','ES','');

/*!40000 ALTER TABLE `ALUGUEL` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table ALUGUELITEM
# ------------------------------------------------------------

DROP TABLE IF EXISTS `ALUGUELITEM`;

CREATE TABLE `ALUGUELITEM` (
  `ID` bigint(20) NOT NULL,
  `ID_ALUGUEL` bigint(20) NOT NULL,
  `ID_ITEM` bigint(20) NOT NULL,
  `VALOR_NEGOCIADO` decimal(19,2) DEFAULT NULL,
  `VALOR_PREVISTO_CLIENTE` decimal(19,2) NOT NULL DEFAULT '0.00',
  `VALOR_PREVISTO_ANUNCIANTE` decimal(19,2) DEFAULT NULL,
  `VALOR_PREVISTO_VENDEDORA` decimal(19,2) NOT NULL,
  `ID_EMAIL` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`ID`),
  UNIQUE KEY `uc_ALUGUELITEM_1` (`ID_EMAIL`),
  KEY `FK688CC232E61A0FB7` (`ID_ALUGUEL`),
  KEY `FK688CC232828534BE` (`ID_ITEM`),
  KEY `FK688CC2321F2E4EC1` (`ID_EMAIL`),
  CONSTRAINT `FK688CC2321F2E4EC1` FOREIGN KEY (`ID_EMAIL`) REFERENCES `MAIL_MESSAGE` (`ID`),
  CONSTRAINT `FK688CC232828534BE` FOREIGN KEY (`ID_ITEM`) REFERENCES `ITEM` (`ID`),
  CONSTRAINT `FK688CC232E61A0FB7` FOREIGN KEY (`ID_ALUGUEL`) REFERENCES `ALUGUEL` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `ALUGUELITEM` WRITE;
/*!40000 ALTER TABLE `ALUGUELITEM` DISABLE KEYS */;

INSERT INTO `ALUGUELITEM` (`ID`, `ID_ALUGUEL`, `ID_ITEM`, `VALOR_NEGOCIADO`, `VALOR_PREVISTO_CLIENTE`, `VALOR_PREVISTO_ANUNCIANTE`, `VALOR_PREVISTO_VENDEDORA`, `ID_EMAIL`)
VALUES
	(1,1,1,100.00,100.00,0.00,2.50,'20180110005643.1.50D3E3FB65E0E9A5@sandboxb41efaf1369d4489b277c0eb484cddd5.mailgun.org'),
	(13,10,1,100.00,30.00,0.00,0.00,NULL),
	(15,9,1,100.00,100.00,0.00,0.00,NULL),
	(16,12,1,200.00,200.00,0.00,5.00,NULL),
	(19,13,1,100.00,100.00,0.00,0.00,NULL);

/*!40000 ALTER TABLE `ALUGUELITEM` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table ALUGUELITEM_LAVANDERIA
# ------------------------------------------------------------

DROP TABLE IF EXISTS `ALUGUELITEM_LAVANDERIA`;

CREATE TABLE `ALUGUELITEM_LAVANDERIA` (
  `ID_ALUGUELITEM` bigint(20) NOT NULL,
  `ID_LAVANDERIA` bigint(20) NOT NULL,
  PRIMARY KEY (`ID_LAVANDERIA`),
  UNIQUE KEY `uc_ALUGUELITEM_LAVANDERIA_1` (`ID_ALUGUELITEM`),
  KEY `FK71175C4826E1C67D` (`ID_ALUGUELITEM`),
  KEY `FK71175C48B02D8F5D` (`ID_LAVANDERIA`),
  CONSTRAINT `FK71175C4826E1C67D` FOREIGN KEY (`ID_ALUGUELITEM`) REFERENCES `ALUGUELITEM` (`ID`),
  CONSTRAINT `FK71175C48B02D8F5D` FOREIGN KEY (`ID_LAVANDERIA`) REFERENCES `LAVANDERIA` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `ALUGUELITEM_LAVANDERIA` WRITE;
/*!40000 ALTER TABLE `ALUGUELITEM_LAVANDERIA` DISABLE KEYS */;

INSERT INTO `ALUGUELITEM_LAVANDERIA` (`ID_ALUGUELITEM`, `ID_LAVANDERIA`)
VALUES
	(15,1),
	(16,2);

/*!40000 ALTER TABLE `ALUGUELITEM_LAVANDERIA` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table ANUNCIANTE
# ------------------------------------------------------------

DROP TABLE IF EXISTS `ANUNCIANTE`;

CREATE TABLE `ANUNCIANTE` (
  `ID_PESSOA` bigint(20) NOT NULL,
  `NUMERO` int(11) DEFAULT NULL,
  `ATIVO` tinyint(1) DEFAULT NULL,
  PRIMARY KEY (`ID_PESSOA`),
  UNIQUE KEY `uc_ANUNCIANTE_1` (`NUMERO`),
  KEY `FK45E19FCAC5517E6` (`ID_PESSOA`),
  CONSTRAINT `FK45E19FCAC5517E6` FOREIGN KEY (`ID_PESSOA`) REFERENCES `PESSOA` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `ANUNCIANTE` WRITE;
/*!40000 ALTER TABLE `ANUNCIANTE` DISABLE KEYS */;

INSERT INTO `ANUNCIANTE` (`ID_PESSOA`, `NUMERO`, `ATIVO`)
VALUES
	(1,1,1);

/*!40000 ALTER TABLE `ANUNCIANTE` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table auth_group
# ------------------------------------------------------------

DROP TABLE IF EXISTS `auth_group`;

CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;



# Dump of table auth_group_permissions
# ------------------------------------------------------------

DROP TABLE IF EXISTS `auth_group_permissions`;

CREATE TABLE `auth_group_permissions` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;



# Dump of table auth_permission
# ------------------------------------------------------------

DROP TABLE IF EXISTS `auth_permission`;

CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;

INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`)
VALUES
	(1,'Can add log entry',1,'add_logentry'),
	(2,'Can change log entry',1,'change_logentry'),
	(3,'Can delete log entry',1,'delete_logentry'),
	(4,'Can add permission',2,'add_permission'),
	(5,'Can change permission',2,'change_permission'),
	(6,'Can delete permission',2,'delete_permission'),
	(7,'Can add group',3,'add_group'),
	(8,'Can change group',3,'change_group'),
	(9,'Can delete group',3,'delete_group'),
	(10,'Can add user',4,'add_user'),
	(11,'Can change user',4,'change_user'),
	(12,'Can delete user',4,'delete_user'),
	(13,'Can add content type',5,'add_contenttype'),
	(14,'Can change content type',5,'change_contenttype'),
	(15,'Can delete content type',5,'delete_contenttype'),
	(16,'Can add session',6,'add_session'),
	(17,'Can change session',6,'change_session'),
	(18,'Can delete session',6,'delete_session'),
	(19,'Can view log entry',1,'view_logentry'),
	(20,'Can view permission',2,'view_permission'),
	(21,'Can view group',3,'view_group'),
	(22,'Can view user',4,'view_user'),
	(23,'Can view content type',5,'view_contenttype'),
	(24,'Can view session',6,'view_session'),
	(25,'Can add aluguel',8,'add_aluguel'),
	(26,'Can change aluguel',8,'change_aluguel'),
	(27,'Can delete aluguel',8,'delete_aluguel'),
	(28,'Can view aluguel',8,'view_aluguel'),
	(29,'Can add aluguelitem',9,'add_aluguelitem'),
	(30,'Can change aluguelitem',9,'change_aluguelitem'),
	(31,'Can delete aluguelitem',9,'delete_aluguelitem'),
	(32,'Can view aluguelitem',9,'view_aluguelitem'),
	(33,'Can add comissao',10,'add_comissao'),
	(34,'Can change comissao',10,'change_comissao'),
	(35,'Can delete comissao',10,'delete_comissao'),
	(36,'Can view comissao',10,'view_comissao'),
	(37,'Can add comissao aluguel',11,'add_comissaoaluguel'),
	(38,'Can change comissao aluguel',11,'change_comissaoaluguel'),
	(39,'Can delete comissao aluguel',11,'delete_comissaoaluguel'),
	(40,'Can view comissao aluguel',11,'view_comissaoaluguel'),
	(41,'Can add configuracoes',12,'add_configuracoes'),
	(42,'Can change configuracoes',12,'change_configuracoes'),
	(43,'Can delete configuracoes',12,'delete_configuracoes'),
	(44,'Can view configuracoes',12,'view_configuracoes'),
	(45,'Can add emplavanderia',13,'add_emplavanderia'),
	(46,'Can change emplavanderia',13,'change_emplavanderia'),
	(47,'Can delete emplavanderia',13,'delete_emplavanderia'),
	(48,'Can view emplavanderia',13,'view_emplavanderia'),
	(49,'Can add item',14,'add_item'),
	(50,'Can change item',14,'change_item'),
	(51,'Can delete item',14,'delete_item'),
	(52,'Can view item',14,'view_item'),
	(53,'Can add lavanderia',15,'add_lavanderia'),
	(54,'Can change lavanderia',15,'change_lavanderia'),
	(55,'Can delete lavanderia',15,'delete_lavanderia'),
	(56,'Can view lavanderia',15,'view_lavanderia'),
	(57,'Can add mail event',16,'add_mailevent'),
	(58,'Can change mail event',16,'change_mailevent'),
	(59,'Can delete mail event',16,'delete_mailevent'),
	(60,'Can view mail event',16,'view_mailevent'),
	(61,'Can add mail message',17,'add_mailmessage'),
	(62,'Can change mail message',17,'change_mailmessage'),
	(63,'Can delete mail message',17,'delete_mailmessage'),
	(64,'Can view mail message',17,'view_mailmessage'),
	(65,'Can add pagamento anunciante',18,'add_pagamentoanunciante'),
	(66,'Can change pagamento anunciante',18,'change_pagamentoanunciante'),
	(67,'Can delete pagamento anunciante',18,'delete_pagamentoanunciante'),
	(68,'Can view pagamento anunciante',18,'view_pagamentoanunciante'),
	(69,'Can add pagamento cliente',19,'add_pagamentocliente'),
	(70,'Can change pagamento cliente',19,'change_pagamentocliente'),
	(71,'Can delete pagamento cliente',19,'delete_pagamentocliente'),
	(72,'Can view pagamento cliente',19,'view_pagamentocliente'),
	(73,'Can add pagamento vendedora',20,'add_pagamentovendedora'),
	(74,'Can change pagamento vendedora',20,'change_pagamentovendedora'),
	(75,'Can delete pagamento vendedora',20,'delete_pagamentovendedora'),
	(76,'Can view pagamento vendedora',20,'view_pagamentovendedora'),
	(77,'Can add pessoa',21,'add_pessoa'),
	(78,'Can change pessoa',21,'change_pessoa'),
	(79,'Can delete pessoa',21,'delete_pessoa'),
	(80,'Can view pessoa',21,'view_pessoa'),
	(81,'Can add preferencia cor',22,'add_preferenciacor'),
	(82,'Can change preferencia cor',22,'change_preferenciacor'),
	(83,'Can delete preferencia cor',22,'delete_preferenciacor'),
	(84,'Can view preferencia cor',22,'view_preferenciacor'),
	(85,'Can add aluguelitem lavanderia',23,'add_aluguelitemlavanderia'),
	(86,'Can change aluguelitem lavanderia',23,'change_aluguelitemlavanderia'),
	(87,'Can delete aluguelitem lavanderia',23,'delete_aluguelitemlavanderia'),
	(88,'Can view aluguelitem lavanderia',23,'view_aluguelitemlavanderia'),
	(89,'Can add anunciante',24,'add_anunciante'),
	(90,'Can change anunciante',24,'change_anunciante'),
	(91,'Can delete anunciante',24,'delete_anunciante'),
	(92,'Can view anunciante',24,'view_anunciante'),
	(93,'Can add cliente',25,'add_cliente'),
	(94,'Can change cliente',25,'change_cliente'),
	(95,'Can delete cliente',25,'delete_cliente'),
	(96,'Can view cliente',25,'view_cliente'),
	(97,'Can add foto item',26,'add_fotoitem'),
	(98,'Can change foto item',26,'change_fotoitem'),
	(99,'Can delete foto item',26,'delete_fotoitem'),
	(100,'Can view foto item',26,'view_fotoitem'),
	(101,'Can add vendedora',27,'add_vendedora'),
	(102,'Can change vendedora',27,'change_vendedora'),
	(103,'Can delete vendedora',27,'delete_vendedora'),
	(104,'Can view vendedora',27,'view_vendedora'),
	(105,'Can add empresa lavanderia',28,'add_empresalavanderia'),
	(106,'Can change empresa lavanderia',28,'change_empresalavanderia'),
	(107,'Can delete empresa lavanderia',28,'delete_empresalavanderia'),
	(108,'Can view empresa lavanderia',28,'view_empresalavanderia'),
	(109,'Can add configuracoes',29,'add_configuracoes'),
	(110,'Can change configuracoes',29,'change_configuracoes'),
	(111,'Can delete configuracoes',29,'delete_configuracoes'),
	(112,'Can view configuracoes',29,'view_configuracoes'),
	(113,'Can add pessoa',30,'add_pessoa'),
	(114,'Can change pessoa',30,'change_pessoa'),
	(115,'Can delete pessoa',30,'delete_pessoa'),
	(116,'Can view pessoa',30,'view_pessoa'),
	(117,'Can add anunciante',31,'add_anunciante'),
	(118,'Can change anunciante',31,'change_anunciante'),
	(119,'Can delete anunciante',31,'delete_anunciante'),
	(120,'Can view anunciante',31,'view_anunciante'),
	(121,'Can add preferencia cor',32,'add_preferenciacor'),
	(122,'Can change preferencia cor',32,'change_preferenciacor'),
	(123,'Can delete preferencia cor',32,'delete_preferenciacor'),
	(124,'Can view preferencia cor',32,'view_preferenciacor'),
	(125,'Can add cliente',33,'add_cliente'),
	(126,'Can change cliente',33,'change_cliente'),
	(127,'Can delete cliente',33,'delete_cliente'),
	(128,'Can view cliente',33,'view_cliente'),
	(129,'Can add vendedora',34,'add_vendedora'),
	(130,'Can change vendedora',34,'change_vendedora'),
	(131,'Can delete vendedora',34,'delete_vendedora'),
	(132,'Can view vendedora',34,'view_vendedora'),
	(133,'Can add item base',35,'add_itembase'),
	(134,'Can change item base',35,'change_itembase'),
	(135,'Can delete item base',35,'delete_itembase'),
	(136,'Can view item base',35,'view_itembase'),
	(137,'Can add item',36,'add_item'),
	(138,'Can change item',36,'change_item'),
	(139,'Can delete item',36,'delete_item'),
	(140,'Can view item',36,'view_item'),
	(141,'Can add aluguel',7,'add_aluguel'),
	(142,'Can change aluguel',7,'change_aluguel'),
	(143,'Can delete aluguel',7,'delete_aluguel'),
	(144,'Can view aluguel',7,'view_aluguel'),
	(145,'Can add aluguel item',37,'add_aluguelitem'),
	(146,'Can change aluguel item',37,'change_aluguelitem'),
	(147,'Can delete aluguel item',37,'delete_aluguelitem'),
	(148,'Can view aluguel item',37,'view_aluguelitem'),
	(149,'Can add aluguel item lavanderia',38,'add_aluguelitemlavanderia'),
	(150,'Can change aluguel item lavanderia',38,'change_aluguelitemlavanderia'),
	(151,'Can delete aluguel item lavanderia',38,'delete_aluguelitemlavanderia'),
	(152,'Can view aluguel item lavanderia',38,'view_aluguelitemlavanderia'),
	(153,'Can add lavanderia',39,'add_lavanderia'),
	(154,'Can change lavanderia',39,'change_lavanderia'),
	(155,'Can delete lavanderia',39,'delete_lavanderia'),
	(156,'Can view lavanderia',39,'view_lavanderia'),
	(157,'Can add empresa lavanderia',40,'add_empresalavanderia'),
	(158,'Can change empresa lavanderia',40,'change_empresalavanderia'),
	(159,'Can delete empresa lavanderia',40,'delete_empresalavanderia'),
	(160,'Can view empresa lavanderia',40,'view_empresalavanderia'),
	(161,'Can add mail message',41,'add_mailmessage'),
	(162,'Can change mail message',41,'change_mailmessage'),
	(163,'Can delete mail message',41,'delete_mailmessage'),
	(164,'Can view mail message',41,'view_mailmessage'),
	(165,'Can add mail event',42,'add_mailevent'),
	(166,'Can change mail event',42,'change_mailevent'),
	(167,'Can delete mail event',42,'delete_mailevent'),
	(168,'Can view mail event',42,'view_mailevent'),
	(169,'Can add pagamento cliente',43,'add_pagamentocliente'),
	(170,'Can change pagamento cliente',43,'change_pagamentocliente'),
	(171,'Can delete pagamento cliente',43,'delete_pagamentocliente'),
	(172,'Can view pagamento cliente',43,'view_pagamentocliente'),
	(173,'Can add pagamento anunciante',44,'add_pagamentoanunciante'),
	(174,'Can change pagamento anunciante',44,'change_pagamentoanunciante'),
	(175,'Can delete pagamento anunciante',44,'delete_pagamentoanunciante'),
	(176,'Can view pagamento anunciante',44,'view_pagamentoanunciante');

/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table auth_user
# ------------------------------------------------------------

DROP TABLE IF EXISTS `auth_user`;

CREATE TABLE `auth_user` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(30) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

LOCK TABLES `auth_user` WRITE;
/*!40000 ALTER TABLE `auth_user` DISABLE KEYS */;

INSERT INTO `auth_user` (`id`, `password`, `last_login`, `is_superuser`, `username`, `first_name`, `last_name`, `email`, `is_staff`, `is_active`, `date_joined`)
VALUES
	(1,'pbkdf2_sha256$120000$3R8SE5C7CdTz$dfsVkoHeEZqQZE3xrot/ab5kskXUiNdJjVevx70XoLk=','2020-04-04 16:11:22.987277',1,'admin','','','admin@admin.com',1,1,'2018-05-03 03:13:23.045144');

/*!40000 ALTER TABLE `auth_user` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table auth_user_groups
# ------------------------------------------------------------

DROP TABLE IF EXISTS `auth_user_groups`;

CREATE TABLE `auth_user_groups` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;



# Dump of table auth_user_user_permissions
# ------------------------------------------------------------

DROP TABLE IF EXISTS `auth_user_user_permissions`;

CREATE TABLE `auth_user_user_permissions` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;



# Dump of table CLIENTE
# ------------------------------------------------------------

DROP TABLE IF EXISTS `CLIENTE`;

CREATE TABLE `CLIENTE` (
  `ID_PESSOA` bigint(20) NOT NULL,
  `ALTURA` decimal(19,2) DEFAULT NULL,
  `COR_CABELO` varchar(255) DEFAULT NULL,
  `TAMANHO_VESTIDO` varchar(255) DEFAULT NULL,
  `TAMANHO_BLUSA` varchar(255) DEFAULT NULL,
  `TAMANHO_CALCA` varchar(255) DEFAULT NULL,
  `TAMANHO_CALCADO` varchar(255) DEFAULT NULL,
  `P_ROUPAS_MONOCROMATICAS` tinyint(1) DEFAULT NULL,
  `P_ROUPAS_ESTAMPADAS` tinyint(1) DEFAULT NULL,
  `P_MARCA_ESTILO` varchar(255) DEFAULT NULL,
  `P_QUEM_INDICOU` varchar(255) DEFAULT NULL,
  `P_PROCURA` varchar(255) DEFAULT NULL,
  `P_ENCONTROU` tinyint(1) DEFAULT NULL,
  `P_JA_ALUGOU_ROUPAS` tinyint(1) DEFAULT NULL,
  `P_RECEBER_ATUALIZACOES` tinyint(1) DEFAULT NULL,
  `P_ALUGARIA_PELA_NET` tinyint(1) DEFAULT NULL,
  `P_SUGESTOES` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`ID_PESSOA`),
  KEY `FK5E1711DAC5517E6` (`ID_PESSOA`),
  CONSTRAINT `FK5E1711DAC5517E6` FOREIGN KEY (`ID_PESSOA`) REFERENCES `PESSOA` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `CLIENTE` WRITE;
/*!40000 ALTER TABLE `CLIENTE` DISABLE KEYS */;

INSERT INTO `CLIENTE` (`ID_PESSOA`, `ALTURA`, `COR_CABELO`, `TAMANHO_VESTIDO`, `TAMANHO_BLUSA`, `TAMANHO_CALCA`, `TAMANHO_CALCADO`, `P_ROUPAS_MONOCROMATICAS`, `P_ROUPAS_ESTAMPADAS`, `P_MARCA_ESTILO`, `P_QUEM_INDICOU`, `P_PROCURA`, `P_ENCONTROU`, `P_JA_ALUGOU_ROUPAS`, `P_RECEBER_ATUALIZACOES`, `P_ALUGARIA_PELA_NET`, `P_SUGESTOES`)
VALUES
	(2,NULL,'','','','','',NULL,NULL,'','','',NULL,NULL,NULL,NULL,'');

/*!40000 ALTER TABLE `CLIENTE` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table COMISSAO
# ------------------------------------------------------------

DROP TABLE IF EXISTS `COMISSAO`;

CREATE TABLE `COMISSAO` (
  `ID` bigint(20) NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;



# Dump of table COMISSAO_ALUGUEL
# ------------------------------------------------------------

DROP TABLE IF EXISTS `COMISSAO_ALUGUEL`;

CREATE TABLE `COMISSAO_ALUGUEL` (
  `ID_COMISSAO` bigint(20) NOT NULL,
  `ID_ALUGUEL` bigint(20) NOT NULL,
  UNIQUE KEY `UK_C4FC44F67393939B` (`ID_ALUGUEL`),
  KEY `FKC4FC44F67D5F913C` (`ID_ALUGUEL`),
  KEY `FKC4FC44F61BD56C9C` (`ID_COMISSAO`),
  CONSTRAINT `FKC4FC44F61BD56C9C` FOREIGN KEY (`ID_COMISSAO`) REFERENCES `COMISSAO` (`ID`),
  CONSTRAINT `FKC4FC44F67D5F913C` FOREIGN KEY (`ID_ALUGUEL`) REFERENCES `ALUGUEL` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;



# Dump of table CONFIGURACOES
# ------------------------------------------------------------

DROP TABLE IF EXISTS `CONFIGURACOES`;

CREATE TABLE `CONFIGURACOES` (
  `ID` bigint(20) NOT NULL AUTO_INCREMENT,
  `LAVAGEM_VC` decimal(19,2) DEFAULT NULL,
  `LAVAGEM_VL` decimal(19,2) DEFAULT NULL,
  `PERCENTUAL_ANUNCIANTE` decimal(5,4) DEFAULT NULL,
  `PERCENTUAL_VENDEDORA` decimal(5,4) DEFAULT NULL,
  `PERCENTUAL_RESERVA` decimal(5,4) DEFAULT NULL,
  PRIMARY KEY (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `CONFIGURACOES` WRITE;
/*!40000 ALTER TABLE `CONFIGURACOES` DISABLE KEYS */;

INSERT INTO `CONFIGURACOES` (`ID`, `LAVAGEM_VC`, `LAVAGEM_VL`, `PERCENTUAL_ANUNCIANTE`, `PERCENTUAL_VENDEDORA`, `PERCENTUAL_RESERVA`)
VALUES
	(1,50.00,100.00,0.5000,0.0250,0.3000);

/*!40000 ALTER TABLE `CONFIGURACOES` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table django_admin_log
# ------------------------------------------------------------

DROP TABLE IF EXISTS `django_admin_log`;

CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) unsigned NOT NULL,
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_auth_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;



# Dump of table django_content_type
# ------------------------------------------------------------

DROP TABLE IF EXISTS `django_content_type`;

CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;

INSERT INTO `django_content_type` (`id`, `app_label`, `model`)
VALUES
	(1,'admin','logentry'),
	(7,'aluguel','aluguel'),
	(37,'aluguel','aluguelitem'),
	(38,'aluguel','aluguelitemlavanderia'),
	(31,'anunciante','anunciante'),
	(3,'auth','group'),
	(2,'auth','permission'),
	(4,'auth','user'),
	(33,'cliente','cliente'),
	(32,'cliente','preferenciacor'),
	(29,'common','configuracoes'),
	(30,'common','pessoa'),
	(5,'contenttypes','contenttype'),
	(36,'item','item'),
	(35,'item','itembase'),
	(40,'lavanderia','empresalavanderia'),
	(39,'lavanderia','lavanderia'),
	(8,'legacy','aluguel'),
	(9,'legacy','aluguelitem'),
	(23,'legacy','aluguelitemlavanderia'),
	(24,'legacy','anunciante'),
	(25,'legacy','cliente'),
	(10,'legacy','comissao'),
	(11,'legacy','comissaoaluguel'),
	(12,'legacy','configuracoes'),
	(13,'legacy','emplavanderia'),
	(28,'legacy','empresalavanderia'),
	(26,'legacy','fotoitem'),
	(14,'legacy','item'),
	(15,'legacy','lavanderia'),
	(16,'legacy','mailevent'),
	(17,'legacy','mailmessage'),
	(18,'legacy','pagamentoanunciante'),
	(19,'legacy','pagamentocliente'),
	(20,'legacy','pagamentovendedora'),
	(21,'legacy','pessoa'),
	(22,'legacy','preferenciacor'),
	(27,'legacy','vendedora'),
	(42,'mensagem','mailevent'),
	(41,'mensagem','mailmessage'),
	(44,'pagamento','pagamentoanunciante'),
	(43,'pagamento','pagamentocliente'),
	(6,'sessions','session'),
	(34,'vendedora','vendedora');

/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table django_migrations
# ------------------------------------------------------------

DROP TABLE IF EXISTS `django_migrations`;

CREATE TABLE `django_migrations` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;

INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`)
VALUES
	(1,'contenttypes','0001_initial','2018-05-03 03:11:41.837985'),
	(2,'auth','0001_initial','2018-05-03 03:11:48.940087'),
	(3,'admin','0001_initial','2018-05-03 03:11:51.156085'),
	(4,'admin','0002_logentry_remove_auto_add','2018-05-03 03:11:51.835511'),
	(5,'contenttypes','0002_remove_content_type_name','2018-05-03 03:11:53.283076'),
	(6,'auth','0002_alter_permission_name_max_length','2018-05-03 03:11:54.101264'),
	(7,'auth','0003_alter_user_email_max_length','2018-05-03 03:11:55.283272'),
	(8,'auth','0004_alter_user_username_opts','2018-05-03 03:11:55.962694'),
	(9,'auth','0005_alter_user_last_login_null','2018-05-03 03:11:56.848477'),
	(10,'auth','0006_require_contenttypes_0002','2018-05-03 03:11:57.515763'),
	(11,'auth','0007_alter_validators_add_error_messages','2018-05-03 03:11:58.200994'),
	(12,'auth','0008_alter_user_username_max_length','2018-05-03 03:11:59.036426'),
	(13,'auth','0009_alter_user_last_name_max_length','2018-05-03 03:11:59.878906'),
	(14,'sessions','0001_initial','2018-05-03 03:12:01.254886'),
	(15,'admin','0003_logentry_add_action_flag_choices','2020-04-03 10:55:47.576945'),
	(16,'legacy','0001_initial','2020-04-03 10:55:48.325904'),
	(17,'legacy','0002_auto_20200403_1124','2020-04-03 11:24:48.233651'),
	(18,'auth','0010_alter_group_name_max_length','2020-04-09 13:54:42.397869'),
	(19,'auth','0011_update_proxy_permissions','2020-04-09 13:54:42.440793'),
	(20,'legacy','0003_auto_20200409_1355','2020-04-09 13:55:30.793010'),
	(21,'common','0001_initial','2020-06-10 00:53:04.437652'),
	(22,'vendedora','0001_initial','2020-06-10 00:53:04.477602'),
	(23,'mensagem','0001_initial','2020-06-10 00:53:04.493610'),
	(24,'anunciante','0001_initial','2020-06-10 00:53:04.525140'),
	(25,'item','0001_initial','2020-06-10 00:53:04.584850'),
	(26,'lavanderia','0001_initial','2020-06-10 00:53:04.635034'),
	(27,'cliente','0001_initial','2020-06-10 00:53:04.707881'),
	(28,'aluguel','0001_initial','2020-06-10 00:53:04.856655'),
	(29,'pagamento','0001_initial','2020-06-10 00:53:04.945599');

/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table django_session
# ------------------------------------------------------------

DROP TABLE IF EXISTS `django_session`;

CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;

INSERT INTO `django_session` (`session_key`, `session_data`, `expire_date`)
VALUES
	('3535hlxcv1u5sfzw4s2jrwq499sv1wiz','ZWRhNjIwMWM3YjFlYjQyNWU5YTIwN2RiM2M1NGM0MWRhY2E1ZWM3Zjp7Il9hdXRoX3VzZXJfaWQiOiIxIiwiX2F1dGhfdXNlcl9iYWNrZW5kIjoiZGphbmdvLmNvbnRyaWIuYXV0aC5iYWNrZW5kcy5Nb2RlbEJhY2tlbmQiLCJfYXV0aF91c2VyX2hhc2giOiJmNzk5OGQ1NmI4MzdkZjJmYmJmOTEyNjVlODVkZDJjZjI5ZmQ4MjAyIn0=','2020-04-18 16:11:22.993997'),
	('dqwr24ufh73o2xi03r2iiovs1qfo5xtt','ZjdkMjI5YTIyMjBlYjIxYjQ3YjZkMDE3NGQ1YzJhYjA5ZGYxMjdmNDp7Il9hdXRoX3VzZXJfaWQiOiIxIiwiX2F1dGhfdXNlcl9iYWNrZW5kIjoiZGphbmdvLmNvbnRyaWIuYXV0aC5iYWNrZW5kcy5Nb2RlbEJhY2tlbmQiLCJfYXV0aF91c2VyX2hhc2giOiJkODQ1MDQ0ZDc2YzdkZTUzYmU2NDc0MmQxZmE2MzY2NjEwOWQwM2MwIn0=','2018-05-17 03:13:51.153956');

/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table EMPLAVANDERIA
# ------------------------------------------------------------

DROP TABLE IF EXISTS `EMPLAVANDERIA`;

CREATE TABLE `EMPLAVANDERIA` (
  `ID` bigint(20) NOT NULL,
  `NOME` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `EMPLAVANDERIA` WRITE;
/*!40000 ALTER TABLE `EMPLAVANDERIA` DISABLE KEYS */;

INSERT INTO `EMPLAVANDERIA` (`ID`, `NOME`)
VALUES
	(1,'Lavanderia');

/*!40000 ALTER TABLE `EMPLAVANDERIA` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table FOTO_ITEM
# ------------------------------------------------------------

DROP TABLE IF EXISTS `FOTO_ITEM`;

CREATE TABLE `FOTO_ITEM` (
  `ID_ITEM` bigint(20) NOT NULL,
  `URL` varchar(255) DEFAULT NULL,
  `URL_THUMBNAIL` varchar(255) DEFAULT NULL,
  `POSITION` int(11) NOT NULL,
  PRIMARY KEY (`ID_ITEM`,`POSITION`),
  KEY `FK80EAA96E828534BE` (`ID_ITEM`),
  CONSTRAINT `FK80EAA96E828534BE` FOREIGN KEY (`ID_ITEM`) REFERENCES `ITEM` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `FOTO_ITEM` WRITE;
/*!40000 ALTER TABLE `FOTO_ITEM` DISABLE KEYS */;

INSERT INTO `FOTO_ITEM` (`ID_ITEM`, `URL`, `URL_THUMBNAIL`, `POSITION`)
VALUES
	(1,'/img/item/default.png','/img/item/default.png',1);

/*!40000 ALTER TABLE `FOTO_ITEM` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table ITEM
# ------------------------------------------------------------

DROP TABLE IF EXISTS `ITEM`;

CREATE TABLE `ITEM` (
  `ID` bigint(20) NOT NULL,
  `TIPO` varchar(255) NOT NULL,
  `REFERENCIA` varchar(255) DEFAULT NULL,
  `ATIVO` tinyint(1) DEFAULT NULL,
  `VALOR_ALUGUEL` decimal(19,2) DEFAULT NULL,
  `VALOR_CAUCAO` decimal(19,2) DEFAULT NULL,
  `DESCRICAO` varchar(255) DEFAULT NULL,
  `DATA_ENTRADA` datetime DEFAULT NULL,
  `ID_PESSOA` bigint(20) NOT NULL,
  `LONGO` tinyint(1) DEFAULT NULL,
  `TAMANHO` varchar(255) DEFAULT NULL,
  `MARCA` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`ID`),
  UNIQUE KEY `uc_ITEM_1` (`REFERENCIA`),
  KEY `FK227313E9012209` (`ID_PESSOA`),
  CONSTRAINT `FK227313E9012209` FOREIGN KEY (`ID_PESSOA`) REFERENCES `ANUNCIANTE` (`ID_PESSOA`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `ITEM` WRITE;
/*!40000 ALTER TABLE `ITEM` DISABLE KEYS */;

INSERT INTO `ITEM` (`ID`, `TIPO`, `REFERENCIA`, `ATIVO`, `VALOR_ALUGUEL`, `VALOR_CAUCAO`, `DESCRICAO`, `DATA_ENTRADA`, `ID_PESSOA`, `LONGO`, `TAMANHO`, `MARCA`)
VALUES
	(1,'V','EX1',1,100.00,100.00,'Exemplo',NULL,1,1,'','marca');

/*!40000 ALTER TABLE `ITEM` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table LAVANDERIA
# ------------------------------------------------------------

DROP TABLE IF EXISTS `LAVANDERIA`;

CREATE TABLE `LAVANDERIA` (
  `ID` bigint(20) NOT NULL,
  `ID_ITEM` bigint(20) NOT NULL,
  `STATUS` varchar(255) DEFAULT NULL,
  `DATA_INICIO` datetime DEFAULT NULL,
  `DATA_FIM` datetime DEFAULT NULL,
  `VALOR` decimal(19,2) DEFAULT NULL,
  `ID_EMPRESA` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`ID`),
  KEY `FK840BC1B828534BE` (`ID_ITEM`),
  KEY `FK840BC1B72924006` (`ID_EMPRESA`),
  CONSTRAINT `FK840BC1B72924006` FOREIGN KEY (`ID_EMPRESA`) REFERENCES `EMPLAVANDERIA` (`ID`),
  CONSTRAINT `FK840BC1B828534BE` FOREIGN KEY (`ID_ITEM`) REFERENCES `ITEM` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `LAVANDERIA` WRITE;
/*!40000 ALTER TABLE `LAVANDERIA` DISABLE KEYS */;

INSERT INTO `LAVANDERIA` (`ID`, `ID_ITEM`, `STATUS`, `DATA_INICIO`, `DATA_FIM`, `VALOR`, `ID_EMPRESA`)
VALUES
	(1,1,'FINALIZADO','2015-09-13 00:00:00','2015-09-15 00:00:00',100.00,NULL),
	(2,1,'FINALIZADO','2018-05-04 00:00:00','2018-05-06 00:00:00',50.00,NULL),
	(5,1,'ANDAMENTO','2020-02-28 00:00:00','2020-02-29 00:00:00',0.00,1);

/*!40000 ALTER TABLE `LAVANDERIA` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table MAIL_EVENT
# ------------------------------------------------------------

DROP TABLE IF EXISTS `MAIL_EVENT`;

CREATE TABLE `MAIL_EVENT` (
  `ID_MAIL_MESSAGE` varchar(255) NOT NULL,
  `STATUS` varchar(255) NOT NULL,
  `TIMESTAMP` varchar(255) NOT NULL,
  PRIMARY KEY (`ID_MAIL_MESSAGE`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `MAIL_EVENT` WRITE;
/*!40000 ALTER TABLE `MAIL_EVENT` DISABLE KEYS */;

INSERT INTO `MAIL_EVENT` (`ID_MAIL_MESSAGE`, `STATUS`, `TIMESTAMP`)
VALUES
	('20130503192659.13651.20287@sandboxfa3852efcfc440fdb675d4067594fb97.mailgun.org','FAILED','1517566925'),
	('20160406234652.71902.4230.01522E94@sandboxb41efaf1369d4489b277c0eb484cddd5.mailgun.org','DELIVERED','1459986417'),
	('20160406235927.622.33829.B0F5F095@sandboxb41efaf1369d4489b277c0eb484cddd5.mailgun.org','DELIVERED','1459987168'),
	('20160407231848.80190.93565.D77A7978@sandboxb41efaf1369d4489b277c0eb484cddd5.mailgun.org','DELIVERED','1460071134'),
	('20160407232243.33366.63065.E5E41D52@sandboxb41efaf1369d4489b277c0eb484cddd5.mailgun.org','DELIVERED','1460071367'),
	('20170622234327.77277.FEF85F9C49B19BD9@sandboxb41efaf1369d4489b277c0eb484cddd5.mailgun.org','DELIVERED','1498175009'),
	('20180110005643.1.50D3E3FB65E0E9A5@sandboxb41efaf1369d4489b277c0eb484cddd5.mailgun.org','DELIVERED','1515545807'),
	('20180202102701.1.C1EE2CF648365AA1@sandboxfa3852efcfc440fdb675d4067594fb97.mailgun.org','DELIVERED','1517567224');

/*!40000 ALTER TABLE `MAIL_EVENT` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table MAIL_MESSAGE
# ------------------------------------------------------------

DROP TABLE IF EXISTS `MAIL_MESSAGE`;

CREATE TABLE `MAIL_MESSAGE` (
  `ID` varchar(255) NOT NULL,
  PRIMARY KEY (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `MAIL_MESSAGE` WRITE;
/*!40000 ALTER TABLE `MAIL_MESSAGE` DISABLE KEYS */;

INSERT INTO `MAIL_MESSAGE` (`ID`)
VALUES
	('20150927014610.115327.56662@DressRentalcuritiba.com.br'),
	('20160407231848.80190.93565.D77A7978@sandboxb41efaf1369d4489b277c0eb484cddd5.mailgun.org'),
	('20160407232243.33366.63065.E5E41D52@sandboxb41efaf1369d4489b277c0eb484cddd5.mailgun.org'),
	('20180110005643.1.50D3E3FB65E0E9A5@sandboxb41efaf1369d4489b277c0eb484cddd5.mailgun.org');

/*!40000 ALTER TABLE `MAIL_MESSAGE` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table PAGAMENTO_ANUNCIANTE
# ------------------------------------------------------------

DROP TABLE IF EXISTS `PAGAMENTO_ANUNCIANTE`;

CREATE TABLE `PAGAMENTO_ANUNCIANTE` (
  `ID_ALUGUELITEM` bigint(20) NOT NULL,
  `VALOR` decimal(19,2) DEFAULT NULL,
  `TIPO` varchar(255) DEFAULT NULL,
  `DATA` datetime DEFAULT NULL,
  `UID` bigint(20) NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`UID`),
  KEY `FKA693D2A326E1C67D` (`ID_ALUGUELITEM`),
  CONSTRAINT `FKA693D2A326E1C67D` FOREIGN KEY (`ID_ALUGUELITEM`) REFERENCES `ALUGUELITEM` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `PAGAMENTO_ANUNCIANTE` WRITE;
/*!40000 ALTER TABLE `PAGAMENTO_ANUNCIANTE` DISABLE KEYS */;

INSERT INTO `PAGAMENTO_ANUNCIANTE` (`ID_ALUGUELITEM`, `VALOR`, `TIPO`, `DATA`, `UID`)
VALUES
	(13,10.00,'DINHEIRO','2018-05-02 00:00:00',1),
	(15,10.00,'DINHEIRO','2019-03-16 00:00:00',2);

/*!40000 ALTER TABLE `PAGAMENTO_ANUNCIANTE` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table PAGAMENTO_CLIENTE
# ------------------------------------------------------------

DROP TABLE IF EXISTS `PAGAMENTO_CLIENTE`;

CREATE TABLE `PAGAMENTO_CLIENTE` (
  `ID_ALUGUEL` bigint(20) NOT NULL,
  `VALOR` decimal(19,2) DEFAULT NULL,
  `TIPO` varchar(255) DEFAULT NULL,
  `DATA` datetime DEFAULT NULL,
  `UID` bigint(20) NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`UID`),
  KEY `FKC22075A1E61A0FB7` (`ID_ALUGUEL`),
  CONSTRAINT `FKC22075A1E61A0FB7` FOREIGN KEY (`ID_ALUGUEL`) REFERENCES `ALUGUEL` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `PAGAMENTO_CLIENTE` WRITE;
/*!40000 ALTER TABLE `PAGAMENTO_CLIENTE` DISABLE KEYS */;

INSERT INTO `PAGAMENTO_CLIENTE` (`ID_ALUGUEL`, `VALOR`, `TIPO`, `DATA`, `UID`)
VALUES
	(10,500.00,'DINHEIRO','2016-07-02 00:00:00',11),
	(10,100.00,'CHEQUE','2016-07-02 00:00:00',12),
	(10,900.00,'DEPOSITO','2016-07-03 00:00:00',13),
	(10,1.00,'DINHEIRO','2018-05-02 00:00:00',14),
	(10,1.00,'DINHEIRO','2019-01-08 00:00:00',15),
	(9,100.00,'DINHEIRO','2019-01-10 00:00:00',18),
	(12,250.00,'DEPOSITO','2018-05-02 00:00:00',25);

/*!40000 ALTER TABLE `PAGAMENTO_CLIENTE` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table PAGAMENTO_VENDEDORA
# ------------------------------------------------------------

DROP TABLE IF EXISTS `PAGAMENTO_VENDEDORA`;

CREATE TABLE `PAGAMENTO_VENDEDORA` (
  `ID_COMISSAO` bigint(20) NOT NULL,
  `DATA` datetime DEFAULT NULL,
  `TIPO` varchar(255) DEFAULT NULL,
  `VALOR` decimal(19,2) DEFAULT NULL,
  KEY `FKEC09FA411BD56C9C` (`ID_COMISSAO`),
  CONSTRAINT `FKEC09FA411BD56C9C` FOREIGN KEY (`ID_COMISSAO`) REFERENCES `COMISSAO` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;



# Dump of table PESSOA
# ------------------------------------------------------------

DROP TABLE IF EXISTS `PESSOA`;

CREATE TABLE `PESSOA` (
  `ID` bigint(20) NOT NULL,
  `NOME` varchar(255) DEFAULT NULL,
  `RG` varchar(255) DEFAULT NULL,
  `CPF` varchar(255) DEFAULT NULL,
  `DATA_NASCIMENTO` datetime DEFAULT NULL,
  `TELEFONE` varchar(255) DEFAULT NULL,
  `CELULAR` varchar(255) DEFAULT NULL,
  `EMAIL` varchar(255) DEFAULT NULL,
  `FACEBOOK` varchar(255) DEFAULT NULL,
  `PROFISSAO` varchar(255) DEFAULT NULL,
  `EMPRESA` varchar(255) DEFAULT NULL,
  `INSERT_DATE` datetime DEFAULT NULL,
  `E_LOGRADOURO` varchar(255) DEFAULT NULL,
  `E_BAIRRO` varchar(255) DEFAULT NULL,
  `E_CIDADE` varchar(255) DEFAULT NULL,
  `E_UF` varchar(255) DEFAULT NULL,
  `E_CEP` varchar(255) DEFAULT NULL,
  `FOTO_URL` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `PESSOA` WRITE;
/*!40000 ALTER TABLE `PESSOA` DISABLE KEYS */;

INSERT INTO `PESSOA` (`ID`, `NOME`, `RG`, `CPF`, `DATA_NASCIMENTO`, `TELEFONE`, `CELULAR`, `EMAIL`, `FACEBOOK`, `PROFISSAO`, `EMPRESA`, `INSERT_DATE`, `E_LOGRADOURO`, `E_BAIRRO`, `E_CIDADE`, `E_UF`, `E_CEP`, `FOTO_URL`)
VALUES
	(1,'Stage','123','118.272.807-35','1987-03-29 00:00:00','(27) 0980-9809','(27) 0909-09090','izontm@gmail.com','','asdasd','asdasd','2015-09-26 22:40:23','asd','aasd','asd','ES','29060-370','/img/pessoa/default.jpg'),
	(2,'Cliente 1','1234','546.054.110-70','1990-01-01 00:00:00','(11) 3333-4444','(27) 9999-99999','email@email.com','','Estudante','','2015-09-26 22:41:14','Rua Teste','Teste','Teste','ES','29030-400','/img/pessoa/default.jpg'),
	(3,'Vendedora 1',NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,'2018-05-02 22:19:16',NULL,NULL,NULL,NULL,NULL,'/img/pessoa/default.jpg');

/*!40000 ALTER TABLE `PESSOA` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table PREFERENCIA_COR
# ------------------------------------------------------------

DROP TABLE IF EXISTS `PREFERENCIA_COR`;

CREATE TABLE `PREFERENCIA_COR` (
  `ID_PESSOA` bigint(20) NOT NULL,
  `COR` varchar(255) DEFAULT NULL,
  `UID` bigint(20) NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`UID`),
  KEY `FK284B36E9234E52D1` (`ID_PESSOA`),
  CONSTRAINT `FK284B36E9234E52D1` FOREIGN KEY (`ID_PESSOA`) REFERENCES `CLIENTE` (`ID_PESSOA`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `PREFERENCIA_COR` WRITE;
/*!40000 ALTER TABLE `PREFERENCIA_COR` DISABLE KEYS */;

INSERT INTO `PREFERENCIA_COR` (`ID_PESSOA`, `COR`, `UID`)
VALUES
	(2,'Verde',73),
	(2,'Azul',74);

/*!40000 ALTER TABLE `PREFERENCIA_COR` ENABLE KEYS */;
UNLOCK TABLES;


# Dump of table Vendedora
# ------------------------------------------------------------

DROP TABLE IF EXISTS `Vendedora`;

CREATE TABLE `Vendedora` (
  `ID` bigint(20) NOT NULL,
  `comissionavel` tinyint(1) NOT NULL DEFAULT '1',
  `usuario` varchar(255) DEFAULT NULL,
  `senha` varchar(255) DEFAULT NULL,
  `user_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`ID`),
  KEY `FK_VENDEDORA_ID_PESSOA` (`ID`),
  CONSTRAINT `FK_VENDEDORA_ID_PESSOA` FOREIGN KEY (`ID`) REFERENCES `PESSOA` (`ID`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

LOCK TABLES `Vendedora` WRITE;
/*!40000 ALTER TABLE `Vendedora` DISABLE KEYS */;

INSERT INTO `Vendedora` (`ID`, `comissionavel`, `usuario`, `senha`, `user_id`)
VALUES
	(1,0,'DressRental','e10adc3949ba59abbe56e057f20f883e',NULL),
	(3,1,NULL,NULL,NULL);

/*!40000 ALTER TABLE `Vendedora` ENABLE KEYS */;
UNLOCK TABLES;



/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;
/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
