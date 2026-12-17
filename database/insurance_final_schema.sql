--
-- PostgreSQL database dump
--

\restrict tvPCFEoM4GP3F1WhAqGAtNhtKa62ZWSP4Y9dqQ3KWzFUmuT9OeSUwRGBC5ZxA1u

-- Dumped from database version 18.7
-- Dumped by pg_dump version 18.7

-- Started on 2026-11-29 19:35:37

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 230 (class 1259 OID 16507)
-- Name: benefitcoverage; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.benefitcoverage (
    benefitid integer NOT NULL,
    customerid integer NOT NULL,
    coveragestartdate date NOT NULL,
    coverageenddate date,
    CONSTRAINT chk_coverage_dates CHECK (((coverageenddate IS NULL) OR (coverageenddate >= coveragestartdate)))
);


ALTER TABLE public.benefitcoverage OWNER TO postgres;

--
-- TOC entry 231 (class 1259 OID 16526)
-- Name: cdc_ny_health; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.cdc_ny_health (
    year integer NOT NULL,
    stateabbr character varying(2),
    statedesc character varying(50),
    locationid character varying(20) NOT NULL,
    locationname character varying(150),
    totalpopulation character varying(30),
    totalpop18plus character varying(30),
    geolocation text,
    diabetes_pct numeric(5,2),
    diabetes_lowci numeric(5,2),
    diabetes_highci numeric(5,2),
    obesity_pct numeric(5,2),
    obesity_lowci numeric(5,2),
    obesity_highci numeric(5,2),
    csmoking_pct numeric(5,2),
    csmoking_lowci numeric(5,2),
    csmoking_highci numeric(5,2),
    lpa_pct numeric(5,2),
    lpa_lowci numeric(5,2),
    lpa_highci numeric(5,2)
);


ALTER TABLE public.cdc_ny_health OWNER TO postgres;

--
-- TOC entry 225 (class 1259 OID 16448)
-- Name: contract_h; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.contract_h (
    contractid integer NOT NULL,
    contractnumber character varying(50) NOT NULL,
    lineofbusiness character varying(100) NOT NULL,
    seriesname character varying(100) NOT NULL,
    planname character varying(100) NOT NULL,
    activitystatus character varying(30),
    activitystatusdate date,
    coveragetype character varying(100),
    billingmethod character varying(50)
);


ALTER TABLE public.contract_h OWNER TO postgres;

--
-- TOC entry 224 (class 1259 OID 16447)
-- Name: contract_h_contractid_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.contract_h ALTER COLUMN contractid ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.contract_h_contractid_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 229 (class 1259 OID 16492)
-- Name: contractbenefit; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.contractbenefit (
    benefitid integer NOT NULL,
    contractid integer NOT NULL,
    ridername character varying(100) NOT NULL,
    policycountcontribution integer,
    CONSTRAINT chk_policy_count CHECK (((policycountcontribution IS NULL) OR (policycountcontribution >= 0)))
);


ALTER TABLE public.contractbenefit OWNER TO postgres;

--
-- TOC entry 228 (class 1259 OID 16491)
-- Name: contractbenefit_benefitid_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.contractbenefit ALTER COLUMN benefitid ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.contractbenefit_benefitid_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 227 (class 1259 OID 16466)
-- Name: contractingpartyinrole; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.contractingpartyinrole (
    contractid integer NOT NULL,
    partyid integer NOT NULL,
    role character varying(50) NOT NULL,
    effectivedate date NOT NULL,
    enddate date,
    CONSTRAINT chk_cpir_dates CHECK (((enddate IS NULL) OR (enddate >= effectivedate)))
);


ALTER TABLE public.contractingpartyinrole OWNER TO postgres;

--
-- TOC entry 226 (class 1259 OID 16460)
-- Name: contractingpartyrole; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.contractingpartyrole (
    role character varying(50) NOT NULL,
    description character varying(255)
);


ALTER TABLE public.contractingpartyrole OWNER TO postgres;

--
-- TOC entry 222 (class 1259 OID 16418)
-- Name: customer; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.customer (
    customerid integer NOT NULL,
    custlastname character varying(100) NOT NULL,
    custfirstname character varying(100) NOT NULL,
    custmiddleinitial character varying(10),
    custsuffix character varying(20),
    custdob date,
    custsalutation character varying(20),
    custemailaddress character varying(255),
    gender character varying(20),
    ssn_tin character varying(30),
    ssntype character varying(20),
    customerlegacyid character varying(50),
    withholdingcode character varying(30),
    preferredlanguage character varying(50),
    startdate date,
    enddate date
);


ALTER TABLE public.customer OWNER TO postgres;

--
-- TOC entry 221 (class 1259 OID 16417)
-- Name: customer_customerid_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.customer ALTER COLUMN customerid ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.customer_customerid_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 232 (class 1259 OID 16536)
-- Name: customerhealthlocation; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.customerhealthlocation (
    customerid integer NOT NULL,
    healthyear integer NOT NULL,
    locationid character varying(20) NOT NULL
);


ALTER TABLE public.customerhealthlocation OWNER TO postgres;

--
-- TOC entry 234 (class 1259 OID 16555)
-- Name: healthdocument; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.healthdocument (
    documentid integer NOT NULL,
    documenttitle character varying(255) NOT NULL,
    datasource character varying(100) NOT NULL,
    documenttype character varying(20) NOT NULL,
    lastupdated date,
    blobpath text NOT NULL,
    topic character varying(100),
    description text,
    CONSTRAINT chk_document_type CHECK (((documenttype)::text = ANY ((ARRAY['PDF'::character varying, 'TXT'::character varying, 'JSON'::character varying])::text[])))
);


ALTER TABLE public.healthdocument OWNER TO postgres;

--
-- TOC entry 233 (class 1259 OID 16554)
-- Name: healthdocument_documentid_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.healthdocument ALTER COLUMN documentid ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.healthdocument_documentid_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 235 (class 1259 OID 16570)
-- Name: healthdocumentmeasure; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.healthdocumentmeasure (
    documentid integer NOT NULL,
    measureid character varying(30) NOT NULL
);


ALTER TABLE public.healthdocumentmeasure OWNER TO postgres;

--
-- TOC entry 223 (class 1259 OID 16428)
-- Name: individualparty; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.individualparty (
    partyid integer NOT NULL,
    customerid integer NOT NULL
);


ALTER TABLE public.individualparty OWNER TO postgres;

--
-- TOC entry 237 (class 1259 OID 16631)
-- Name: ml_model_performance; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.ml_model_performance (
    model_name character varying(100) NOT NULL,
    r2 numeric(10,6),
    mae numeric(10,6),
    rmse numeric(10,6)
);


ALTER TABLE public.ml_model_performance OWNER TO postgres;

--
-- TOC entry 236 (class 1259 OID 16619)
-- Name: mv_regional_health_summary; Type: MATERIALIZED VIEW; Schema: public; Owner: postgres
--

CREATE MATERIALIZED VIEW public.mv_regional_health_summary AS
 SELECT year,
    stateabbr,
    count(*) AS total_locations,
    round(avg(diabetes_pct), 2) AS avg_diabetes,
    round(avg(obesity_pct), 2) AS avg_obesity,
    round(avg(csmoking_pct), 2) AS avg_smoking,
    round(avg(lpa_pct), 2) AS avg_physical_inactivity,
    count(*) FILTER (WHERE (diabetes_pct > (12)::numeric)) AS high_diabetes_locations
   FROM public.cdc_ny_health
  GROUP BY year, stateabbr
  WITH NO DATA;


ALTER MATERIALIZED VIEW public.mv_regional_health_summary OWNER TO postgres;

--
-- TOC entry 238 (class 1259 OID 16637)
-- Name: nlp_research_topics; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.nlp_research_topics (
    topic_id integer NOT NULL,
    topic_name character varying(200) NOT NULL,
    keywords text
);


ALTER TABLE public.nlp_research_topics OWNER TO postgres;

--
-- TOC entry 219 (class 1259 OID 16396)
-- Name: party; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.party (
    partyid integer NOT NULL,
    partytype character varying(20) NOT NULL,
    displayname character varying(100) NOT NULL,
    CONSTRAINT chk_party_type CHECK (((partytype)::text = ANY ((ARRAY['Individual'::character varying, 'Trust'::character varying])::text[])))
);


ALTER TABLE public.party OWNER TO postgres;

--
-- TOC entry 220 (class 1259 OID 16405)
-- Name: trust; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.trust (
    partyid integer NOT NULL,
    trustname character varying(100) NOT NULL,
    trustidentifier character varying(50)
);


ALTER TABLE public.trust OWNER TO postgres;

--
-- TOC entry 4945 (class 2606 OID 16515)
-- Name: benefitcoverage benefitcoverage_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.benefitcoverage
    ADD CONSTRAINT benefitcoverage_pkey PRIMARY KEY (benefitid, customerid, coveragestartdate);


--
-- TOC entry 4948 (class 2606 OID 16534)
-- Name: cdc_ny_health cdc_ny_health_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.cdc_ny_health
    ADD CONSTRAINT cdc_ny_health_pkey PRIMARY KEY (year, locationid);


--
-- TOC entry 4935 (class 2606 OID 16459)
-- Name: contract_h contract_h_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.contract_h
    ADD CONSTRAINT contract_h_pkey PRIMARY KEY (contractid);


--
-- TOC entry 4942 (class 2606 OID 16500)
-- Name: contractbenefit contractbenefit_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.contractbenefit
    ADD CONSTRAINT contractbenefit_pkey PRIMARY KEY (benefitid);


--
-- TOC entry 4939 (class 2606 OID 16475)
-- Name: contractingpartyinrole contractingpartyinrole_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.contractingpartyinrole
    ADD CONSTRAINT contractingpartyinrole_pkey PRIMARY KEY (contractid, partyid, role, effectivedate);


--
-- TOC entry 4937 (class 2606 OID 16465)
-- Name: contractingpartyrole contractingpartyrole_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.contractingpartyrole
    ADD CONSTRAINT contractingpartyrole_pkey PRIMARY KEY (role);


--
-- TOC entry 4929 (class 2606 OID 16427)
-- Name: customer customer_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.customer
    ADD CONSTRAINT customer_pkey PRIMARY KEY (customerid);


--
-- TOC entry 4951 (class 2606 OID 16543)
-- Name: customerhealthlocation customerhealthlocation_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.customerhealthlocation
    ADD CONSTRAINT customerhealthlocation_pkey PRIMARY KEY (customerid, healthyear);


--
-- TOC entry 4954 (class 2606 OID 16569)
-- Name: healthdocument healthdocument_blobpath_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.healthdocument
    ADD CONSTRAINT healthdocument_blobpath_key UNIQUE (blobpath);


--
-- TOC entry 4956 (class 2606 OID 16567)
-- Name: healthdocument healthdocument_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.healthdocument
    ADD CONSTRAINT healthdocument_pkey PRIMARY KEY (documentid);


--
-- TOC entry 4958 (class 2606 OID 16576)
-- Name: healthdocumentmeasure healthdocumentmeasure_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.healthdocumentmeasure
    ADD CONSTRAINT healthdocumentmeasure_pkey PRIMARY KEY (documentid, measureid);


--
-- TOC entry 4931 (class 2606 OID 16436)
-- Name: individualparty individualparty_customerid_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.individualparty
    ADD CONSTRAINT individualparty_customerid_key UNIQUE (customerid);


--
-- TOC entry 4933 (class 2606 OID 16434)
-- Name: individualparty individualparty_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.individualparty
    ADD CONSTRAINT individualparty_pkey PRIMARY KEY (partyid);


--
-- TOC entry 4961 (class 2606 OID 16636)
-- Name: ml_model_performance ml_model_performance_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ml_model_performance
    ADD CONSTRAINT ml_model_performance_pkey PRIMARY KEY (model_name);


--
-- TOC entry 4963 (class 2606 OID 16645)
-- Name: nlp_research_topics nlp_research_topics_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.nlp_research_topics
    ADD CONSTRAINT nlp_research_topics_pkey PRIMARY KEY (topic_id);


--
-- TOC entry 4925 (class 2606 OID 16404)
-- Name: party party_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.party
    ADD CONSTRAINT party_pkey PRIMARY KEY (partyid);


--
-- TOC entry 4927 (class 2606 OID 16411)
-- Name: trust trust_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.trust
    ADD CONSTRAINT trust_pkey PRIMARY KEY (partyid);


--
-- TOC entry 4946 (class 1259 OID 16596)
-- Name: idx_benefitcoverage_customerid; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_benefitcoverage_customerid ON public.benefitcoverage USING btree (customerid);


--
-- TOC entry 4949 (class 1259 OID 16593)
-- Name: idx_cdc_diabetes_pct; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_cdc_diabetes_pct ON public.cdc_ny_health USING btree (diabetes_pct DESC);

ALTER TABLE public.cdc_ny_health CLUSTER ON idx_cdc_diabetes_pct;


--
-- TOC entry 4943 (class 1259 OID 16595)
-- Name: idx_contractbenefit_contractid; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_contractbenefit_contractid ON public.contractbenefit USING btree (contractid);


--
-- TOC entry 4940 (class 1259 OID 16597)
-- Name: idx_contractingparty_partyid; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_contractingparty_partyid ON public.contractingpartyinrole USING btree (partyid);


--
-- TOC entry 4959 (class 1259 OID 16599)
-- Name: idx_healthdocumentmeasure_measureid; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_healthdocumentmeasure_measureid ON public.healthdocumentmeasure USING btree (measureid);


--
-- TOC entry 4952 (class 1259 OID 16598)
-- Name: idx_healthlocation_year_location; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_healthlocation_year_location ON public.customerhealthlocation USING btree (healthyear, locationid);


--
-- TOC entry 4970 (class 2606 OID 16501)
-- Name: contractbenefit fk_benefit_contract; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.contractbenefit
    ADD CONSTRAINT fk_benefit_contract FOREIGN KEY (contractid) REFERENCES public.contract_h(contractid);


--
-- TOC entry 4973 (class 2606 OID 16544)
-- Name: customerhealthlocation fk_chl_customer; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.customerhealthlocation
    ADD CONSTRAINT fk_chl_customer FOREIGN KEY (customerid) REFERENCES public.customer(customerid);


--
-- TOC entry 4974 (class 2606 OID 16549)
-- Name: customerhealthlocation fk_chl_health; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.customerhealthlocation
    ADD CONSTRAINT fk_chl_health FOREIGN KEY (healthyear, locationid) REFERENCES public.cdc_ny_health(year, locationid);


--
-- TOC entry 4971 (class 2606 OID 16516)
-- Name: benefitcoverage fk_coverage_benefit; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.benefitcoverage
    ADD CONSTRAINT fk_coverage_benefit FOREIGN KEY (benefitid) REFERENCES public.contractbenefit(benefitid);


--
-- TOC entry 4972 (class 2606 OID 16521)
-- Name: benefitcoverage fk_coverage_customer; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.benefitcoverage
    ADD CONSTRAINT fk_coverage_customer FOREIGN KEY (customerid) REFERENCES public.customer(customerid);


--
-- TOC entry 4967 (class 2606 OID 16476)
-- Name: contractingpartyinrole fk_cpir_contract; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.contractingpartyinrole
    ADD CONSTRAINT fk_cpir_contract FOREIGN KEY (contractid) REFERENCES public.contract_h(contractid);


--
-- TOC entry 4968 (class 2606 OID 16481)
-- Name: contractingpartyinrole fk_cpir_party; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.contractingpartyinrole
    ADD CONSTRAINT fk_cpir_party FOREIGN KEY (partyid) REFERENCES public.party(partyid);


--
-- TOC entry 4969 (class 2606 OID 16486)
-- Name: contractingpartyinrole fk_cpir_role; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.contractingpartyinrole
    ADD CONSTRAINT fk_cpir_role FOREIGN KEY (role) REFERENCES public.contractingpartyrole(role);


--
-- TOC entry 4975 (class 2606 OID 16577)
-- Name: healthdocumentmeasure fk_hdm_document; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.healthdocumentmeasure
    ADD CONSTRAINT fk_hdm_document FOREIGN KEY (documentid) REFERENCES public.healthdocument(documentid);


--
-- TOC entry 4965 (class 2606 OID 16442)
-- Name: individualparty fk_individual_customer; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.individualparty
    ADD CONSTRAINT fk_individual_customer FOREIGN KEY (customerid) REFERENCES public.customer(customerid);


--
-- TOC entry 4966 (class 2606 OID 16437)
-- Name: individualparty fk_individual_party; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.individualparty
    ADD CONSTRAINT fk_individual_party FOREIGN KEY (partyid) REFERENCES public.party(partyid);


--
-- TOC entry 4964 (class 2606 OID 16412)
-- Name: trust fk_trust_party; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.trust
    ADD CONSTRAINT fk_trust_party FOREIGN KEY (partyid) REFERENCES public.party(partyid);


-- Completed on 2026-11-29 19:35:37

--
-- PostgreSQL database dump complete
--

\unrestrict tvPCFEoM4GP3F1WhAqGAtNhtKa62ZWSP4Y9dqQ3KWzFUmuT9OeSUwRGBC5ZxA1u

