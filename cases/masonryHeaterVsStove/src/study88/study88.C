#include "fvCFD.H"
#include "timeFunctionObject.H"
#include "sampledSurfaces.H"
#include "addToRunTimeSelectionTable.H"
#include "radLayerWall.H"
#include <fstream>
#include <iomanip>
#include <vector>
#include <algorithm>
namespace Foam { namespace functionObjects {
class study88:public timeFunctionObject {
 bool samples_,test_;label steps_;scalar next_,last_;autoPtr<sampledSurfaces> surfaces_;bool full_;
 bool window(scalar t) const {return t<300-1e-8 || (t>=7200-1e-8&&t<7500-1e-8)||(t>=14400-1e-8&&t<14700-1e-8)||(t>=21600-1e-8&&t<21900-1e-8)||(t>=28800-1e-8&&t<29100-1e-8);}
 scalar nextEvent(scalar t)const {scalar h=window(t)?.625:60;scalar n=(floor((t+1e-7)/h)+1)*h;for(scalar s:{scalar(300),scalar(7200),scalar(7500),scalar(14400),scalar(14700),scalar(21600),scalar(21900),scalar(28800),scalar(29100)})if(s>t+1e-7)n=min(n,s);return n;}
 void sample(const fvMesh& m,bool cross,bool patches){
  OStringStream os;os<<"type surfaces; surfaceFormat vtk; formatOptions {vtk {format ascii;}} interpolate true; fields "<<(patches?"(T qr)":"(T U)")<<"; surfaces {";
  if(patches)os<<"floor {type patch; patches (floor); interpolate false;} heater {type patch; patches (heater); interpolate false;}";
  else {os<<"head {type cuttingPlane; point (0 1.12 0); normal (0 1 0); interpolate true;} ankle {type cuttingPlane; point (0 0.075 0); normal (0 1 0); interpolate true;} section {type cuttingPlane; point (0 0 3.45); normal (0 0 1); interpolate true;}";if(cross)os<<"cross {type cuttingPlane; point (6.05 0 0); normal (1 0 0); interpolate true;}";}
  os<<"}";IStringStream is(os.str());dictionary d(is);
  if(!surfaces_)surfaces_.reset(new sampledSurfaces("planes",m,d));else surfaces_->read(d);surfaces_->write();
 }
public:
 TypeName("study88");
 study88(const word& name,const Time& t,const dictionary& d):timeFunctionObject(name,t),samples_(d.getOrDefault("samples",true)),test_(d.getOrDefault("test",false)),steps_(d.getOrDefault<label>("steps",50)),next_(0),last_(-GREAT),full_(true){}
 bool read(const dictionary& d){return true;}
 bool adjustTimeStep(){if(samples_){scalar remaining=nextEvent(time_.value())-time_.value();if(remaining>1e-9)const_cast<Time&>(time_).setDeltaT(min(time_.deltaTValue(),remaining),false);}return true;}
 bool write(){return true;}
 bool execute(){
 const fvMesh& m=time_.lookupObject<fvMesh>(polyMesh::defaultRegion);
 const auto& T=m.lookupObject<volScalarField>("T");const auto& U=m.lookupObject<volVectorField>("U");const auto& rho=m.lookupObject<volScalarField>("rho");const auto& p=m.lookupObject<volScalarField>("p");const auto& phi=m.lookupObject<surfaceScalarField>("phi");const auto& V=m.V();const auto& C=m.C();scalar t=time_.value(),dt=time_.deltaTValue();
 bool due=t>=next_-1e-7;bool sampleNow=test_||due||time_.writeTime();
 if(!sampleNow)return true;
 next_=nextEvent(t);last_=t;
 DynamicList<scalar> row;std::vector<std::string> names;
 auto add=[&](std::string n,scalar x){names.push_back(n);row.append(x);};
 add("t_s",t);add("dt_s",dt);add("wall_s",time_.elapsedClockTime());
 scalar mass=0,H=0,intp=0,leak=0,makeup=0,minT=GREAT,maxT=-GREAT;vector minP(Zero),maxP(Zero);
 forAll(V,i){mass+=rho[i]*V[i];H+=rho[i]*1005*(T[i]-268.15)*V[i];intp+=p[i]*V[i];leak+=rho[i]*1005*(T[i]-268.15)*V[i]/9000;if(T[i]<minT){minT=T[i];minP=C[i];}if(T[i]>maxT){maxT=T[i];maxP=C[i];}}
 if(m.foundObject<volScalarField>("heaterMakeup"))makeup=gSum(m.lookupObject<volScalarField>("heaterMakeup").primitiveField()*V);
 for(scalar* v:{&mass,&H,&intp,&leak})reduce(*v,sumOp<scalar>());
 add("mass_kg",mass);add("H_J",H);add("intp_J",intp);add("Qleak_W",leak);add("Qmakeup_W",makeup);
 scalar gmin=minT,gmax=maxT;reduce(gmin,minOp<scalar>());reduce(gmax,maxOp<scalar>());
 label mr=minT==gmin?Pstream::myProcNo():labelMax,xr=maxT==gmax?Pstream::myProcNo():labelMax;reduce(mr,minOp<label>());reduce(xr,minOp<label>());if(mr!=Pstream::myProcNo())minP=vector(Zero);if(xr!=Pstream::myProcNo())maxP=vector(Zero);reduce(minP,sumOp<vector>());reduce(maxP,sumOp<vector>());
 add("Tmin_K",gmin);add("Tmin_x",minP.x());add("Tmin_y",minP.y());add("Tmin_z",minP.z());add("Tmax_K",gmax);add("Tmax_x",maxP.x());add("Tmax_y",maxP.y());add("Tmax_z",maxP.z());add("Umax_m_s",gMax(mag(U.primitiveField())));
 scalar volume=gSum(V);add("V_m3",volume);
 const wordList zn({"all","ankle","headWhole","ceiling","clip","living","kitchen","sofaAir","ankleEx"});
 for(const word& z:zn){scalar vol=0,sum=0;forAll(V,i){const auto& c=C[i];bool ex=!(c.x()>4.5&&c.x()<7.5&&c.z()>2.1&&c.z()<4.9);bool head=c.y()>1&&c.y()<1.2;bool in=z=="all"||(z=="ankle"&&c.y()<.2)||(z=="headWhole"&&head)||(z=="ceiling"&&c.y()>2.2)||(z=="clip"&&head&&ex)||(z=="living"&&head&&c.x()<4.5)||(z=="kitchen"&&head&&c.x()>7.5)||(z=="sofaAir"&&c.x()>3&&c.x()<4&&c.z()>2.4&&c.z()<4.6&&c.y()>.4&&c.y()<1.2)||(z=="ankleEx"&&c.y()<.2&&ex);if(in){vol+=V[i];sum+=V[i]*T[i];}}reduce(vol,sumOp<scalar>());reduce(sum,sumOp<scalar>());add(z.c_str()+std::string("_K"),sum/max(vol,SMALL));}
 List<scalarList> tv(Pstream::nProcs());DynamicList<scalar> mine;
 forAll(V,i){const auto& c=C[i];if(c.y()>1&&c.y()<1.2&&!(c.x()>4.5&&c.x()<7.5&&c.z()>2.1&&c.z()<4.9)){mine.append(T[i]);mine.append(V[i]);}}
 tv[Pstream::myProcNo()]=scalarList(mine);Pstream::gatherList(tv);scalar p10=0,p90=0;
 if(Pstream::master()){std::vector<std::pair<scalar,scalar>> data;scalar v=0;for(const auto& part:tv)for(label i=0;i<part.size();i+=2){data.emplace_back(part[i],part[i+1]);v+=part[i+1];}std::sort(data.begin(),data.end());scalar accum=0;bool got=false;for(const auto& x:data){accum+=x.second;if(!got&&accum>=.1*v){p10=x.first;got=true;}if(accum>=.9*v){p90=x.first;break;}}}
 add("clip_p10_K",p10);add("clip_p90_K",p90);add("clip_spread_K",p90-p10);
 for(const word n:wordList({"frontGap","intake"})){label b=m.boundaryMesh().findPatchID(n);scalar pos=0,neg=0,hpos=0,hneg=0,ts=0;forAll(phi.boundaryField()[b],i){scalar ph=phi.boundaryField()[b][i],tt=T.boundaryField()[b][i];pos+=max(ph,scalar(0));neg+=max(-ph,scalar(0));hpos+=max(ph,scalar(0))*1005*(tt-268.15);hneg+=max(-ph,scalar(0))*1005*(tt-268.15);ts+=mag(ph)*tt;}for(scalar* v:{&pos,&neg,&hpos,&hneg,&ts})reduce(*v,sumOp<scalar>());add(n.c_str()+std::string("_mout_kg_s"),pos);add(n.c_str()+std::string("_min_kg_s"),neg);add(n.c_str()+std::string("_hout_W"),hpos);add(n.c_str()+std::string("_hin_W"),hneg);add(n.c_str()+std::string("_Tflux_K"),ts/max(pos+neg,SMALL));}
 const auto& aw=m.lookupObject<volScalarField>("assembledWallHeatFlux");const auto& qr=m.lookupObject<volScalarField>("qr");const auto& wh=m.lookupObject<volScalarField>("wallHeatFlux");
 for(const word n:wordList({"heater","intake","windows","doors","frontGap","walls","floor","ceiling","sofa","table","counter"})){label b=m.boundaryMesh().findPatchID(n);const auto& a=m.magSf().boundaryField()[b];scalar qc=gSum(aw.boundaryField()[b]*a),qrad=gSum(qr.boundaryField()[b]*a),qwh=gSum(wh.boundaryField()[b]*a),stored=0;
 if(isA<radLayerWallFvPatchScalarField>(T.boundaryField()[b]))stored=gSum(refCast<const radLayerWallFvPatchScalarField>(T.boundaryField()[b]).storedEnergy()*a);
 add(n.c_str()+std::string("_Qconv_intoAir_W"),qc);add(n.c_str()+std::string("_Qrad_absorbed_W"),qrad);add(n.c_str()+std::string("_wallHeatFlux_W"),qwh);add(n.c_str()+std::string("_stored_J"),stored);
 scalar A=gSum(a),Ts=gSum(T.boundaryField()[b]*a)/max(A,SMALL);add(n.c_str()+std::string("_Tmean_K"),Ts);
 if(n=="floor"){add("floor_Tmin_K",gMin(T.boundaryField()[b]));add("floor_Tmax_K",gMax(T.boundaryField()[b]));scalar ar=0,st=0;forAll(a,i){auto c=m.Cf().boundaryField()[b][i];if(c.x()>3.5&&c.x()<5.5&&c.z()>2.4&&c.z()<4.6){ar+=a[i];st+=a[i]*T.boundaryField()[b][i];}}reduce(ar,sumOp<scalar>());reduce(st,sumOp<scalar>());add("floor_front_K",st/max(ar,SMALL));}}
 // Twelve highest flux Courant numbers, with true cell bounding sizes.
 auto fs=fvc::surfaceSum(mag(phi));std::vector<std::pair<scalar,label>> ranks;forAll(V,i)ranks.emplace_back(.5*dt*fs()[i]/(rho[i]*V[i]),i);std::partial_sort(ranks.begin(),ranks.begin()+min(label(12),label(ranks.size())),ranks.end(),[](const auto&a,const auto&b){return a.first>b.first;});
 List<scalarList> candidates(Pstream::nProcs());auto& mc=candidates[Pstream::myProcNo()];mc.setSize(120,0);
 for(label j=0;j<min(label(12),label(ranks.size()));j++){label i=ranks[j].second;vector lo(GREAT,GREAT,GREAT),hi(-GREAT,-GREAT,-GREAT);for(label pt:m.cellPoints()[i]){lo=Foam::min(lo,m.points()[pt]);hi=Foam::max(hi,m.points()[pt]);}mc[10*j]=ranks[j].first;mc[10*j+1]=mag(U[i]);for(direction d=0;d<3;d++){mc[10*j+2+d]=C[i][d];mc[10*j+5+d]=hi[d]-lo[d];}mc[10*j+8]=i;mc[10*j+9]=Pstream::myProcNo();}Pstream::gatherList(candidates);
 if(Pstream::master()){
 fileName dir=m.time().globalPath()/"postProcessing"/"metrics";mkDir(dir);bool exists=isFile(dir/"metrics.csv");std::ofstream out((dir/"metrics.csv").c_str(),std::ios::app);out<<std::setprecision(14);if(!exists){for(label i=0;i<label(names.size());i++)out<<(i?",":"")<<names[i];out<<'\n';}forAll(row,i)out<<(i?",":"")<<row[i];out<<'\n';
 std::vector<scalarList> top;for(const auto& part:candidates)for(label j=0;j<12;j++){scalarList rec(10);for(label k=0;k<10;k++)rec[k]=part[10*j+k];top.push_back(rec);}std::sort(top.begin(),top.end(),[](const auto&a,const auto&b){return a[0]>b[0];});std::ofstream co((dir/"courant.csv").c_str(),std::ios::app);co<<std::setprecision(14);for(label j=0;j<12;j++){co<<t<<','<<j+1;for(scalar v:top[j])co<<','<<v;co<<'\n';}}
 if(samples_&&due){bool cross=mag(t/2.5-round(t/2.5))<1e-6||!window(t);sample(m,cross,false);if(cross)sample(m,true,true);}
 if(test_&&time_.timeIndex()>=steps_)const_cast<Time&>(time_).writeAndEnd();
 return true;
 }
};
defineTypeNameAndDebug(study88,0);addToRunTimeSelectionTable(functionObject,study88,dictionary);
}}
