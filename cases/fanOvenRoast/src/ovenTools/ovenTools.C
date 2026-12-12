#include "fvCFD.H"
#include "fixedTemperatureConstraint.H"
#include "basicThermo.H"
#include "turbulentFluidThermoModel.H"
#include "fvMeshFunctionObject.H"
#include "interpolationCellPoint.H"
#include "addToRunTimeSelectionTable.H"
#include <fstream>
#include <algorithm>
namespace Foam { namespace fv {
class meteredTemperatureConstraint : public fixedTemperatureConstraint {
 autoPtr<fvScalarMatrix> raw_; volScalarField power_;
 public:
 TypeName("meteredTemperatureConstraint");
 meteredTemperatureConstraint(const word& n,const word& t,const dictionary& d,const fvMesh& m):fixedTemperatureConstraint(n,t,d,m),power_(IOobject("ringHeatRate",m.time().timeName(),m,IOobject::NO_READ,IOobject::AUTO_WRITE),m,dimensionedScalar(dimPower/dimVolume,Zero)){}
 void constrain(fvMatrix<scalar>& eqn,const label i) override {raw_.reset(new fvScalarMatrix(eqn));fixedTemperatureConstraint::constrain(eqn,i);}
 void correct(volScalarField& h) override {if(raw_.valid()){scalarField r(raw_->residual());power_=dimensionedScalar(dimPower/dimVolume,Zero);for(label c:cells_)power_[c]=-r[c]/mesh_.V()[c];}}
};
defineTypeNameAndDebug(meteredTemperatureConstraint,0);addToRunTimeSelectionTable(option,meteredTemperatureConstraint,dictionary);
} namespace functionObjects {
class ovenMonitor:public fvMeshFunctionObject {
 scalar setT_; labelList near_; List<pointField> pts_; List<labelList> ids_; std::ofstream out_,fit_; bool started_=false;
 public:
 TypeName("ovenMonitor");
 ovenMonitor(const word& n,const Time& t,const dictionary& d):fvMeshFunctionObject(n,t,d),setT_(d.get<scalar>("setTemperature")) {
 DynamicList<label> nc;forAll(mesh_.C(),c){point p=mesh_.C()[c];scalar best=GREAT;for(int j=0;j<1500;++j){scalar a=constant::mathematical::twoPi*j/1500.;scalar co=cos(a),si=sin(a);scalar x=.264+.170*sign(co)*pow(mag(co),.8),y=.235+.095*sign(si)*pow(mag(si),.8);best=min(best,sqr(p.x()-x)+sqr(p.y()-y));}if(best<.0004)nc.append(c);}near_=nc;
 pts_.setSize(7);ids_.setSize(7);
 point starts[7]={{0,.395,.005},{0,.095,.005},{.028,.195,.005},{.264,.330001,.005},{.264,.120001,.005},{.264,0,.005},{.264,.330001,.005}};
 point ends[7]={{.025,.395,.005},{.025,.095,.005},{.028,.295,.005},{.264,.49,.005},{.264,.139999,.005},{.264,.117,.005},{.264,.49,.005}};
 for(int l=0;l<7;++l){int N=400;pts_[l].setSize(N);ids_[l].setSize(N);for(int i=0;i<N;++i){pts_[l][i]=starts[l]+(ends[l]-starts[l])*((i+.5)/N);ids_[l][i]=mesh_.findCell(pts_[l][i]);}}
 if(Pstream::master()){fileName dir=t.globalPath()/"postProcessing"/"monitors";mkDir(dir);out_.open((dir/"monitors.csv").c_str());fit_.open((dir/"fit.csv").c_str());fit_<<"time_s,max_exit_speed_m_s\n";out_<<"time_s,heat_skinUpper_W_per_m,heat_skinLower_W_per_m,speed_near_skin_m_s";const char* names[]={"exit_top","exit_bottom","intake","above_breast","bird_to_pan","under_pan"};for(int l=0;l<6;++l)out_<<","<<names[l]<<"_out_m2_s,"<<names[l]<<"_in_m2_s,"<<names[l]<<"_out_share,"<<names[l]<<"_in_share";out_<<",T_mean_K,T_std_K,T_p05_K,volume_deficit_gt10_share,volume_deficit_gt30_share,T_above_040_K,T_below_010_K,T_pan_mean_K,T_pan_min_K,speed_mean_m_s,ring_heat_W_per_m,exit_highest_speed_m_s,breast_highest_speed_m_s\n";}
 write();
 }
 bool execute() override {scalar t=mesh_.time().value();if(t>=2&&t<=3.0000001){const auto& U=mesh_.lookupObject<volVectorField>("U");interpolationCellPoint<vector> interp(U);scalar mx=0;for(int l=0;l<2;++l)forAll(pts_[l],i){label c=ids_[l][i];if(c>=0)mx=max(mx,mag(interp.interpolate(pts_[l][i],c)));}reduce(mx,maxOp<scalar>());if(Pstream::master()){fit_.precision(12);fit_<<t<<","<<mx<<"\n";fit_.flush();}}return true;}
 bool write() override {
 const auto& T=mesh_.lookupObject<volScalarField>("T");const auto& U=mesh_.lookupObject<volVectorField>("U");const auto& V=mesh_.V();
 scalar sum[13]={};scalar Tmin=GREAT;List<scalarField> allT(Pstream::nProcs()),allV(Pstream::nProcs());allT[Pstream::myProcNo()]=T.primitiveField();allV[Pstream::myProcNo()]=V;Pstream::gatherList(allT);Pstream::gatherList(allV);
 forAll(T,c){scalar v=V[c],tt=T[c],s=mag(U[c]);point p=mesh_.C()[c];sum[0]+=v;sum[1]+=v*tt;sum[2]+=v*tt*tt;sum[3]+=v*(setT_-tt>10);sum[4]+=v*(setT_-tt>30);sum[5]+=v*s;if(p.y()>.40){sum[6]+=v;sum[7]+=v*tt;}if(p.y()<.10){sum[8]+=v;sum[9]+=v*tt;}if(p.x()>.067&&p.x()<.461&&p.y()>.120&&p.y()<.180){sum[10]+=v;sum[11]+=v*tt;Tmin=min(Tmin,tt);}}
 scalar nV=0,nS=0;for(label c:near_){nV+=V[c];nS+=V[c]*mag(U[c]);}reduce(nV,sumOp<scalar>());reduce(nS,sumOp<scalar>());for(auto& v:sum)reduce(v,sumOp<scalar>());reduce(Tmin,minOp<scalar>());
 scalar heat[2]={0,0};const auto& thermo=mesh_.lookupObject<basicThermo>(basicThermo::dictName);const auto& turb=mesh_.lookupObject<compressible::turbulenceModel>(turbulenceModel::propertiesName);auto ae=turb.alphaEff();
 for(int j=0;j<2;++j){label b=mesh_.boundaryMesh().findPatchID(j==0?"skinUpper":"skinLower");heat[j]=-gSum(ae().boundaryField()[b]*thermo.he().boundaryField()[b].snGrad()*mesh_.magSf().boundaryField()[b])/.01;}
 scalar ring=0;if(mesh_.foundObject<volScalarField>("ringHeatRate")){const auto& r=mesh_.lookupObject<volScalarField>("ringHeatRate");ring=gSum(r.primitiveField()*V)/.01;}
 interpolationCellPoint<vector> interp(U);scalar flux[6][2]={{0}},maxExit=0,maxBreast=0;
 for(int l=0;l<7;++l){scalar ds=(l<2?.025:l==2?.1:l==4?.019998:l==5?.117:.159999)/pts_[l].size();forAll(pts_[l],i){label c=ids_[l][i];if(c<0)continue;vector u=interp.interpolate(pts_[l][i],c);scalar vn=l==0?u.y():l==1?-u.y():l==2?-u.x():u.x();if(l<6){flux[l][0]+=max(vn,scalar(0))*ds;flux[l][1]+=max(-vn,scalar(0))*ds;}if(l<2)maxExit=max(maxExit,mag(u));if(l==6)maxBreast=max(maxBreast,mag(u));}}
 for(int l=0;l<6;++l)for(int j=0;j<2;++j)reduce(flux[l][j],sumOp<scalar>());reduce(maxExit,maxOp<scalar>());reduce(maxBreast,maxOp<scalar>());
 if(Pstream::master()){std::vector<std::pair<scalar,scalar>> sorted;forAll(allT,r)forAll(allT[r],i)sorted.push_back({allT[r][i],allV[r][i]});std::sort(sorted.begin(),sorted.end());scalar acc=0,p05=sorted[0].first;for(auto p:sorted){acc+=p.second;if(acc>=.05*sum[0]){p05=p.first;break;}}
 scalar mean=sum[1]/sum[0],fan=flux[0][0]+flux[1][0];out_.precision(10);out_<<mesh_.time().value()<<","<<heat[0]<<","<<heat[1]<<","<<nS/nV;for(int l=0;l<6;++l)out_<<","<<flux[l][0]<<","<<flux[l][1]<<","<<(fan>1e-12?flux[l][0]/fan:0)<<","<<(fan>1e-12?flux[l][1]/fan:0);out_<<","<<mean<<","<<sqrt(max(scalar(0),sum[2]/sum[0]-mean*mean))<<","<<p05<<","<<sum[3]/sum[0]<<","<<sum[4]/sum[0]<<","<<sum[7]/sum[6]<<","<<sum[9]/sum[8]<<","<<sum[11]/sum[10]<<","<<Tmin<<","<<sum[5]/sum[0]<<","<<ring<<","<<maxExit<<","<<maxBreast<<"\n";out_.flush();}
 return true;
 }
};defineTypeNameAndDebug(ovenMonitor,0);addToRunTimeSelectionTable(functionObject,ovenMonitor,dictionary);
}}
